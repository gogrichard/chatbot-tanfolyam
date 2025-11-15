from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import os
from dotenv import load_dotenv
import json
from datetime import datetime

from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm_client import LLMClient
from src.monitoring import MonitoringService
from src.feedback_service import FeedbackService

load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize services
vector_store = VectorStore()
retriever = Retriever(vector_store)
llm_client = LLMClient()
monitoring = MonitoringService()
feedback_service = FeedbackService()

# Session storage (in production, use Redis or database)
conversations = {}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/monitoring')
def monitoring_dashboard():
    return render_template('monitoring.html')


@app.route('/api/query', methods=['POST'])
def query():
    try:
        data = request.json
        question = data.get('question', '')
        session_id = data.get('session_id', 'default')

        if not question:
            return jsonify({'error': 'Kérdés megadása kötelező'}), 400

        # Initialize conversation history
        if session_id not in conversations:
            conversations[session_id] = []

        # Start monitoring
        query_start = datetime.now()

        # Retrieve relevant context
        retrieval_start = datetime.now()
        retrieved_chunks = retriever.retrieve(question, top_k=5, score_threshold=0.5)  # 0.7 helyett 0.5
        retrieval_time = (datetime.now() - retrieval_start).total_seconds()

        if not retrieved_chunks:
            return jsonify({'error': 'Nem találtam releváns információt a dokumentumban'}), 404

        # Build context
        context = "\n\n".join([chunk['text'] for chunk in retrieved_chunks])

        # Build conversation history
        history = conversations[session_id][-3:]  # Last 3 messages

        # Generate streaming response
        def generate():
            first_token_sent = False
            first_token_time = None
            full_response = ""

            for chunk in llm_client.generate_streaming_response(question, context, history):
                if not first_token_sent:
                    first_token_time = (datetime.now() - query_start).total_seconds()
                    first_token_sent = True

                full_response += chunk
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            # End of stream
            total_time = (datetime.now() - query_start).total_seconds()

            # Save to conversation history
            conversations[session_id].append({
                'question': question,
                'answer': full_response,
                'timestamp': datetime.now().isoformat()
            })

            # Log metrics
            monitoring.log_query(
                question=question,
                answer=full_response,
                retrieval_time=retrieval_time,
                first_token_time=first_token_time,
                total_time=total_time,
                num_chunks=len(retrieved_chunks),
                session_id=session_id
            )

            # Send metadata
            metadata_dict = {
                'metadata': {
                    'retrieval_time': retrieval_time,
                    'first_token_time': first_token_time,
                    'total_time': total_time,
                    'num_chunks': len(retrieved_chunks),
                    'chunks': [{'text': c['text'][:200] + '...', 'score': c['score']} for c in retrieved_chunks]
                }
            }
            yield f"data: {json.dumps(metadata_dict)}\n\n"

            yield "data: [DONE]\n\n"

        return Response(stream_with_context(generate()), mimetype='text/event-stream')

    except Exception as e:
        print(f"Error in query: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_document():
    """Upload and process a new PDF document"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'Nincs fájl csatolva'}), 400

        file = request.files['file']

        # Check if filename is empty
        if file.filename == '':
            return jsonify({'error': 'Nincs fájl kiválasztva'}), 400

        # Check file extension
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Csak PDF fájlok engedélyezettek'}), 400

        # Save uploaded file temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            file.save(temp_file.name)
            temp_path = temp_file.name

        try:
            from src.document_processor import DocumentProcessor
            from src.embeddings import EmbeddingService

            # Process document
            processor = DocumentProcessor(chunk_size=500, chunk_overlap=50)
            chunks = processor.process_document(temp_path)

            if not chunks:
                return jsonify({'error': 'Nem sikerült feldolgozni a dokumentumot'}), 500

            # Generate embeddings
            embedding_service = EmbeddingService()
            texts = [chunk['text'] for chunk in chunks]
            embeddings = embedding_service.generate_embeddings_batch(texts, batch_size=50)

            # Delete existing collection and create new one
            try:
                vector_store.delete_collection()
            except:
                pass

            vector_store.create_collection(vector_size=len(embeddings[0]))

            # Insert documents
            vector_store.insert_documents(chunks, embeddings)

            # Clean up temp file
            os.remove(temp_path)

            return jsonify({
                'message': 'Dokumentum sikeresen feltöltve és feldolgozva',
                'chunks': len(chunks),
                'filename': file.filename
            }), 200

        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e

    except Exception as e:
        print(f"Error uploading document: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get monitoring metrics"""
    try:
        metrics = monitoring.get_metrics()
        return jsonify(metrics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/sessions/<session_id>/history', methods=['GET'])
def get_history(session_id):
    """Get conversation history for a session"""
    history = conversations.get(session_id, [])
    return jsonify({'history': history})


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'vector_store': vector_store.is_initialized(),
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/evaluate', methods=['POST'])
def run_evaluation():
    """Run evaluation after document upload"""
    try:
        print("\nÉrtékelés indítása...")

        # Import here to catch any import errors
        from evaluation.run_all_evaluations import run_all_evaluations

        # Pass the existing vector_store instance to avoid database locking
        results = run_all_evaluations(vector_store=vector_store)

        return jsonify({
            'status': 'success',
            'message': 'Értékelés sikeresen befejezve',
            'results': results
        }), 200

    except ImportError as e:
        error_msg = f"Import hiba: {str(e)}. Kérlek futtasd: pip install -r requirements.txt"
        print(f"Hiba: {error_msg}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': error_msg}), 500

    except Exception as e:
        error_msg = f"Értékelési hiba: {str(e)}"
        print(f"Hiba: {error_msg}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': error_msg}), 500


@app.route('/evaluation-results')
def evaluation_results():
    """Show evaluation results page"""
    return render_template('evaluation_results.html')


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback for a response"""
    try:
        data = request.json

        query_id = data.get('query_id', f"query_{datetime.now().timestamp()}")
        session_id = data.get('session_id', 'default')
        question = data.get('question', '')
        answer = data.get('answer', '')
        rating = data.get('rating')
        feedback_text = data.get('feedback_text')
        helpful = data.get('helpful')
        accurate = data.get('accurate')
        complete = data.get('complete')

        if not rating or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400

        feedback = feedback_service.add_feedback(
            query_id=query_id,
            session_id=session_id,
            question=question,
            answer=answer,
            rating=rating,
            feedback_text=feedback_text,
            helpful=helpful,
            accurate=accurate,
            complete=complete
        )

        return jsonify({
            'status': 'success',
            'message': 'Köszönjük a visszajelzést!',
            'feedback_id': feedback['id']
        }), 200

    except Exception as e:
        print(f"Error submitting feedback: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/feedback/stats', methods=['GET'])
def get_feedback_stats():
    """Get feedback statistics"""
    try:
        stats = feedback_service.get_feedback_stats()
        trends = feedback_service.analyze_feedback_trends()

        return jsonify({
            'stats': stats,
            'trends': trends
        }), 200

    except Exception as e:
        print(f"Error getting feedback stats: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/feedback-dashboard')
def feedback_dashboard():
    """Show feedback dashboard page"""
    return render_template('feedback_dashboard.html')


@app.route('/api/reranking/compare', methods=['POST'])
def compare_reranking():
    """Compare simple vs advanced reranking methods"""
    try:
        data = request.json
        query = data.get('query', '')

        if not query:
            return jsonify({'error': 'Query is required'}), 400

        comparison = retriever.compare_reranking_methods(query, top_k=5)

        return jsonify({
            'status': 'success',
            'query': query,
            'comparison': comparison
        }), 200

    except Exception as e:
        print(f"Error comparing reranking: {e}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Check if vector store is initialized
    if not vector_store.is_initialized():
        print("\n⚠️  FIGYELEM: A vektor adatbázis nincs inicializálva!")
        print("Futtasd le a következő parancsot: python scripts/process_documents.py\n")

    # Disable reloader to avoid Qdrant lock issues
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True, use_reloader=False)
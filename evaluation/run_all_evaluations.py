"""Run all three evaluation levels and return results"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from evaluation.rag_evaluation import evaluate_rag
from evaluation.prompt_evaluation import evaluate_prompts
from datetime import datetime
import json


def run_all_evaluations(vector_store=None):
    """Run all three evaluation levels and return combined results"""

    results = {
        'timestamp': datetime.now().isoformat(),
        'evaluations': {}
    }

    print("=" * 70)
    print("TELJES ÉRTÉKELÉSI FOLYAMAT")
    print("=" * 70)

    # 1. RAG Level Evaluation
    print("\n[1/3] RAG szintű értékelés futtatása...")
    try:
        rag_results = evaluate_rag(vector_store=vector_store)
        results['evaluations']['rag'] = {
            'status': 'success',
            'summary': rag_results['summary'],
            'results': rag_results['results']
        }
        print("RAG értékelés befejezve")
    except Exception as e:
        print(f"RAG értékelés sikertelen: {e}")
        results['evaluations']['rag'] = {
            'status': 'error',
            'error': str(e)
        }

    # 2. Prompt Level Evaluation
    print("\n[2/3] Prompt szintű értékelés futtatása...")
    try:
        prompt_results = evaluate_prompts()
        results['evaluations']['prompt'] = {
            'status': 'success',
            'summary': prompt_results['summary'],
            'results': prompt_results['results']
        }
        print("Prompt értékelés befejezve")
    except Exception as e:
        print(f"Prompt értékelés sikertelen: {e}")
        results['evaluations']['prompt'] = {
            'status': 'error',
            'error': str(e)
        }

    # 3. Application Level Evaluation (simplified internal version)
    print("\n[3/3] Alkalmazás szintű értékelés futtatása...")
    try:
        # Import test cases
        from evaluation.test_cases import APP_TEST_CASES

        # Run simplified version that doesn't require HTTP calls
        app_results = []
        total_latency = 0
        successful_queries = 0

        # Import services for internal testing
        from src.retriever import Retriever
        from src.llm_client import LLMClient
        import time

        retriever_obj = Retriever(vector_store)
        llm_client_obj = LLMClient()

        for idx, test_case in enumerate(APP_TEST_CASES[:5], 1):  # Test first 5 cases
            test_name = test_case.get('name', f'Test {idx}')
            print(f"  [{idx}/5] Testing: {test_name}")

            # Get the first query from steps
            if 'steps' in test_case and len(test_case['steps']) > 0:
                query = test_case['steps'][0]['query']
            else:
                print(f"    Skipping - no steps found")
                continue

            if not query:  # Skip empty queries
                print(f"    Skipping - empty query")
                continue

            try:
                start_time = time.time()

                # Retrieval
                retrieval_start = time.time()
                context_docs = retriever_obj.retrieve(query, top_k=5)
                retrieval_time = time.time() - retrieval_start

                # Generation
                if context_docs:
                    context = "\n\n".join([doc['text'] for doc in context_docs[:3]])
                    generation_start = time.time()
                    response = llm_client_obj.generate_response(query, context)
                    generation_time = time.time() - generation_start

                    total_time = time.time() - start_time
                    total_latency += total_time
                    successful_queries += 1

                    app_results.append({
                        'name': test_name,
                        'query': query,
                        'retrieval_time': retrieval_time,
                        'generation_time': generation_time,
                        'total_time': total_time,
                        'success': True
                    })
                    print(f"    Success - {total_time:.2f}s")
                else:
                    app_results.append({
                        'name': test_name,
                        'query': query,
                        'error': 'No context retrieved',
                        'success': False
                    })
                    print(f"    Failed - No context")

            except Exception as e:
                app_results.append({
                    'name': test_name,
                    'query': query,
                    'error': str(e),
                    'success': False
                })
                print(f"    Error - {str(e)}")

        avg_latency = total_latency / successful_queries if successful_queries > 0 else 0

        results['evaluations']['application'] = {
            'status': 'success',
            'summary': {
                'total_tests': len(app_results),
                'successful_tests': successful_queries,
                'avg_latency': avg_latency,
                'avg_retrieval_time': sum(r.get('retrieval_time', 0) for r in app_results if r['success']) / successful_queries if successful_queries > 0 else 0,
                'avg_generation_time': sum(r.get('generation_time', 0) for r in app_results if r['success']) / successful_queries if successful_queries > 0 else 0
            },
            'results': app_results
        }
        print("Alkalmazás értékelés befejezve")
    except Exception as e:
        print(f"Alkalmazás értékelés sikertelen: {e}")
        results['evaluations']['application'] = {
            'status': 'error',
            'error': str(e)
        }

    # Save combined results
    os.makedirs('evaluation_results', exist_ok=True)
    output_file = f'evaluation_results/combined_evaluation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print("TELJES ÉRTÉKELÉS BEFEJEZVE")
    print("=" * 70)
    print(f"\nEredmények mentve: {output_file}")

    return results


if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()
    run_all_evaluations()

"""RAG Level Evaluation - Tests retrieval quality"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vector_store import VectorStore
from src.retriever import Retriever
from evaluation.test_cases import RAG_TEST_CASES
import json
from datetime import datetime


def calculate_precision_recall(retrieved_docs, expected_keywords):
    """Calculate precision and recall for retrieved documents"""
    # Count how many expected keywords appear in retrieved docs
    found_keywords = 0
    for keyword in expected_keywords:
        for doc in retrieved_docs:
            if keyword.lower() in doc['text'].lower():
                found_keywords += 1
                break

    precision = found_keywords / len(expected_keywords) if expected_keywords else 0
    recall = found_keywords / len(expected_keywords) if expected_keywords else 0

    return precision, recall


def calculate_mrr(retrieved_docs, expected_keywords):
    """Calculate Mean Reciprocal Rank"""
    # Find the rank of the first relevant document
    for rank, doc in enumerate(retrieved_docs, 1):
        for keyword in expected_keywords:
            if keyword.lower() in doc['text'].lower():
                return 1.0 / rank
    return 0.0


def evaluate_rag(vector_store=None):
    """Run RAG level evaluation"""
    print("=" * 70)
    print("RAG SZINTŰ ÉRTÉKELÉS")
    print("=" * 70)

    # Initialize
    if vector_store is None:
        vector_store = VectorStore()

    if not vector_store.is_initialized():
        print("\nHIBA: A vektor adatbázis nincs inicializálva!")
        print("Futtasd le: python scripts/process_documents.py")
        return

    retriever = Retriever(vector_store)

    results = []
    total_precision = 0
    total_recall = 0
    total_mrr = 0
    successful_retrievals = 0

    print(f"\nFuttatok {len(RAG_TEST_CASES)} teszt esetet...\n")

    for idx, test_case in enumerate(RAG_TEST_CASES, 1):
        query = test_case['query']
        expected_keywords = test_case['expected_keywords']
        relevance_threshold = test_case['relevance_threshold']

        print(f"\n[{idx}/{len(RAG_TEST_CASES)}] {query}")

        try:
            # Retrieve documents
            retrieved_docs = retriever.retrieve(
                query=query,
                top_k=5,
                score_threshold=relevance_threshold
            )

            if retrieved_docs:
                # Calculate metrics
                precision, recall = calculate_precision_recall(retrieved_docs, expected_keywords)
                mrr = calculate_mrr(retrieved_docs, expected_keywords)
                avg_score = sum(doc['score'] for doc in retrieved_docs) / len(retrieved_docs)

                total_precision += precision
                total_recall += recall
                total_mrr += mrr
                successful_retrievals += 1

                result = {
                    'query': query,
                    'num_retrieved': len(retrieved_docs),
                    'precision': precision,
                    'recall': recall,
                    'mrr': mrr,
                    'avg_score': avg_score,
                    'top_scores': [doc['score'] for doc in retrieved_docs[:3]],
                    'success': True
                }

                print(f"  ✓ Visszakeresve: {len(retrieved_docs)} dokumentum")
                print(f"  📊 Precision: {precision:.2f}, Recall: {recall:.2f}, MRR: {mrr:.2f}")
                print(f"  🎯 Átlagos relevancia: {avg_score:.3f}")
            else:
                result = {
                    'query': query,
                    'num_retrieved': 0,
                    'precision': 0,
                    'recall': 0,
                    'mrr': 0,
                    'avg_score': 0,
                    'top_scores': [],
                    'success': False
                }
                print(f"  ✗ Nem találtam releváns dokumentumot")

            results.append(result)

        except Exception as e:
            print(f"  ✗ Hiba: {e}")
            results.append({
                'query': query,
                'error': str(e),
                'success': False
            })

    # Calculate overall metrics
    avg_precision = total_precision / successful_retrievals if successful_retrievals > 0 else 0
    avg_recall = total_recall / successful_retrievals if successful_retrievals > 0 else 0
    avg_mrr = total_mrr / successful_retrievals if successful_retrievals > 0 else 0
    success_rate = successful_retrievals / len(RAG_TEST_CASES)

    # Print summary
    print("\n" + "=" * 70)
    print("ÖSSZEGZÉS")
    print("=" * 70)
    print(f"\n📊 Sikeres visszakeresések: {successful_retrievals}/{len(RAG_TEST_CASES)} ({success_rate*100:.1f}%)")
    print(f"📏 Átlagos Precision: {avg_precision:.3f}")
    print(f"📏 Átlagos Recall: {avg_recall:.3f}")
    print(f"📏 Átlagos MRR: {avg_mrr:.3f}")
    print(f"📏 F1 Score: {2 * avg_precision * avg_recall / (avg_precision + avg_recall) if (avg_precision + avg_recall) > 0 else 0:.3f}")

    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'test_type': 'RAG_LEVEL',
        'summary': {
            'total_tests': len(RAG_TEST_CASES),
            'successful_retrievals': successful_retrievals,
            'success_rate': success_rate,
            'avg_precision': avg_precision,
            'avg_recall': avg_recall,
            'avg_mrr': avg_mrr,
            'f1_score': 2 * avg_precision * avg_recall / (avg_precision + avg_recall) if (avg_precision + avg_recall) > 0 else 0
        },
        'results': results
    }

    os.makedirs('evaluation_results', exist_ok=True)
    output_file = f'evaluation_results/rag_evaluation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Eredmények mentve: {output_file}")
    print("=" * 70)

    return output


if __name__ == '__main__':
    evaluate_rag()
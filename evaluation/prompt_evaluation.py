"""Prompt Level Evaluation - Tests LLM response quality"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.llm_client import LLMClient
from evaluation.test_cases import PROMPT_TEST_CASES
import json
from datetime import datetime
from openai import OpenAI


class LLMAsJudge:
    """Uses LLM to judge response quality"""

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4-turbo-preview"

    def check_context_relevance(self, query: str, context: str, response: str) -> dict:
        """Check if response is relevant to context"""

        prompt = f"""Értékeld az alábbi AI asszisztens válaszát. Pontosan elemezd, hogy a válasz:

1. Releváns-e a kérdéshez
2. Megfelel-e a megadott kontextusnak
3. Tartalmaz-e olyan információt, ami nincs a kontextusban (hallucináció)

KÉRDÉS:
{query}

KONTEXTUS:
{context}

AI VÁLASZ:
{response}

Add meg az értékelést JSON formátumban:
{{
    "relevant_to_query": true/false,
    "relevant_to_context": true/false,
    "contains_hallucination": true/false,
    "score": 0-10,
    "explanation": "rövid indoklás"
}}"""

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            result = json.loads(completion.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error in LLM judge: {e}")
            return {
                "relevant_to_query": False,
                "relevant_to_context": False,
                "contains_hallucination": True,
                "score": 0,
                "explanation": f"Error: {str(e)}"
            }


def check_expected_elements(response: str, expected_elements: list) -> dict:
    """Check if response contains expected elements"""
    found_elements = []
    missing_elements = []

    for element in expected_elements:
        if element.lower() in response.lower():
            found_elements.append(element)
        else:
            missing_elements.append(element)

    coverage = len(found_elements) / len(expected_elements) if expected_elements else 0

    return {
        'found_elements': found_elements,
        'missing_elements': missing_elements,
        'coverage': coverage
    }


def evaluate_prompts():
    """Run prompt level evaluation"""
    print("=" * 70)
    print("PROMPT SZINTŰ ÉRTÉKELÉS")
    print("=" * 70)

    llm_client = LLMClient()
    judge = LLMAsJudge()

    results = []
    total_score = 0
    total_coverage = 0
    hallucination_count = 0
    successful_tests = 0

    print(f"\nFuttatok {len(PROMPT_TEST_CASES)} teszt esetet...\n")

    for idx, test_case in enumerate(PROMPT_TEST_CASES, 1):
        query = test_case['query']
        context = test_case['context']
        expected_elements = test_case['expected_elements']
        check_hallucination = test_case['check_hallucination']

        print(f"\n[{idx}/{len(PROMPT_TEST_CASES)}] {query}")

        try:
            # Generate response
            response = llm_client.generate_response(query, context)

            # Check expected elements
            element_check = check_expected_elements(response, expected_elements)

            # LLM as judge
            if check_hallucination:
                judge_result = judge.check_context_relevance(query, context, response)
            else:
                judge_result = {
                    'relevant_to_query': True,
                    'relevant_to_context': True,
                    'contains_hallucination': False,
                    'score': 8,
                    'explanation': 'No hallucination check requested'
                }

            # Calculate metrics
            total_score += judge_result['score']
            total_coverage += element_check['coverage']

            if judge_result['contains_hallucination']:
                hallucination_count += 1

            successful_tests += 1

            result = {
                'query': query,
                'response': response,
                'expected_elements': expected_elements,
                'element_check': element_check,
                'judge_evaluation': judge_result,
                'success': True
            }

            print(f"  ✓ Válasz generálva")
            print(f"  📊 Lefedettség: {element_check['coverage']*100:.0f}%")
            print(f"  🎯 LLM Judge Score: {judge_result['score']}/10")
            if judge_result['contains_hallucination']:
                print(f"  ⚠️  Hallucináció észlelve!")

            results.append(result)

        except Exception as e:
            print(f"  ✗ Hiba: {e}")
            results.append({
                'query': query,
                'error': str(e),
                'success': False
            })

    # Calculate overall metrics
    avg_score = total_score / successful_tests if successful_tests > 0 else 0
    avg_coverage = total_coverage / successful_tests if successful_tests > 0 else 0
    hallucination_rate = hallucination_count / successful_tests if successful_tests > 0 else 0

    # Print summary
    print("\n" + "=" * 70)
    print("ÖSSZEGZÉS")
    print("=" * 70)
    print(f"\n📊 Sikeres tesztek: {successful_tests}/{len(PROMPT_TEST_CASES)} ({successful_tests/len(PROMPT_TEST_CASES)*100:.1f}%)")
    print(f"📏 Átlagos LLM Judge Score: {avg_score:.2f}/10")
    print(f"📏 Átlagos elemfedettség: {avg_coverage*100:.1f}%")
    print(f"⚠️  Hallucinációs arány: {hallucination_rate*100:.1f}%")

    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'test_type': 'PROMPT_LEVEL',
        'summary': {
            'total_tests': len(PROMPT_TEST_CASES),
            'successful_tests': successful_tests,
            'avg_score': avg_score,
            'avg_coverage': avg_coverage,
            'hallucination_count': hallucination_count,
            'hallucination_rate': hallucination_rate
        },
        'results': results
    }

    os.makedirs('evaluation_results', exist_ok=True)
    output_file = f'evaluation_results/prompt_evaluation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Eredmények mentve: {output_file}")
    print("=" * 70)

    return output


if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()
    evaluate_prompts()
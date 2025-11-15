"""Application Level Evaluation - End-to-end testing"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import requests
import time
import json
from datetime import datetime
from evaluation.test_cases import APP_TEST_CASES


BASE_URL = "http://localhost:5000"


def check_health():
    """Check if the application is running"""
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def send_query(question: str, session_id: str) -> dict:
    """Send a query and return response with metrics"""
    start_time = time.time()
    first_token_time = None
    full_response = ""

    try:
        response = requests.post(
            f"{BASE_URL}/api/query",
            json={"question": question, "session_id": session_id},
            stream=True,
            timeout=30
        )

        response.raise_for_status()

        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data = line_str[6:]

                    if data == '[DONE]':
                        break

                    try:
                        parsed = json.loads(data)

                        if 'chunk' in parsed:
                            if first_token_time is None:
                                first_token_time = time.time() - start_time
                            full_response += parsed['chunk']
                    except:
                        pass

        total_time = time.time() - start_time

        return {
            'success': True,
            'response': full_response,
            'first_token_time': first_token_time,
            'total_time': total_time,
            'error': None
        }

    except Exception as e:
        return {
            'success': False,
            'response': None,
            'first_token_time': None,
            'total_time': time.time() - start_time,
            'error': str(e)
        }


def check_response_contains(response: str, expected_keywords: list) -> dict:
    """Check if response contains expected keywords"""
    found = []
    missing = []

    for keyword in expected_keywords:
        if keyword.lower() in response.lower():
            found.append(keyword)
        else:
            missing.append(keyword)

    coverage = len(found) / len(expected_keywords) if expected_keywords else 0

    return {
        'found': found,
        'missing': missing,
        'coverage': coverage
    }


def evaluate_app():
    """Run application level evaluation"""
    print("=" * 70)
    print("ALKALMAZÁS SZINTŰ ÉRTÉKELÉS")
    print("=" * 70)

    # Check health
    print("\n1. Alkalmazás elérhetőségének ellenőrzése...")
    if not check_health():
        print("❌ HIBA: Az alkalmazás nem elérhető!")
        print("Indítsd el az alkalmazást: python app.py")
        return

    print("✓ Az alkalmazás elérhető\n")

    results = []
    total_latency = 0
    total_first_token = 0
    failed_tests = 0
    successful_tests = 0

    print(f"2. Futtatás {len(APP_TEST_CASES)} teszt eset...\n")

    for idx, test_case in enumerate(APP_TEST_CASES, 1):
        name = test_case['name']
        steps = test_case['steps']
        expected_latency_max = test_case['expected_latency_max']

        print(f"\n[{idx}/{len(APP_TEST_CASES)}] {name}")

        session_id = f"eval_session_{idx}_{int(time.time())}"
        test_result = {
            'name': name,
            'steps': [],
            'total_time': 0,
            'success': True
        }

        test_start = time.time()

        for step_idx, step in enumerate(steps, 1):
            query = step['query']
            print(f"  Lépés {step_idx}: {query[:50]}...")

            # Check for expected error
            if step.get('expect_error', False):
                # Test with empty query should fail fast
                result = send_query(query, session_id)

                step_result = {
                    'query': query,
                    'expected_error': True,
                    'got_error': not result['success'],
                    'passed': not result['success']
                }

                if step_result['passed']:
                    print(f"    ✓ Elvárt hiba detektálva")
                else:
                    print(f"    ✗ Nem kaptunk hibát üres kérdésnél")
                    test_result['success'] = False

                test_result['steps'].append(step_result)
                continue

            # Send query
            result = send_query(query, session_id)

            if not result['success']:
                print(f"    ✗ Hiba a lekérdezésnél: {result['error']}")
                test_result['success'] = False
                failed_tests += 1
                test_result['steps'].append({
                    'query': query,
                    'error': result['error'],
                    'passed': False
                })
                continue

            # Check response content
            expected_contains = step.get('expected_response_contains', [])
            if expected_contains:
                content_check = check_response_contains(result['response'], expected_contains)
                passed = content_check['coverage'] >= 0.5  # At least 50% of keywords

                step_result = {
                    'query': query,
                    'response_length': len(result['response']),
                    'first_token_time': result['first_token_time'],
                    'total_time': result['total_time'],
                    'content_check': content_check,
                    'passed': passed
                }

                if passed:
                    print(f"    ✓ Válasz OK ({result['total_time']:.2f}s, lefedettség: {content_check['coverage']*100:.0f}%)")
                    total_latency += result['total_time']
                    if result['first_token_time']:
                        total_first_token += result['first_token_time']
                else:
                    print(f"    ✗ Válasz hiányos (lefedettség: {content_check['coverage']*100:.0f}%)")
                    print(f"       Hiányzó kulcsszavak: {', '.join(content_check['missing'])}")
                    test_result['success'] = False
            else:
                step_result = {
                    'query': query,
                    'response_length': len(result['response']),
                    'first_token_time': result['first_token_time'],
                    'total_time': result['total_time'],
                    'passed': True
                }
                print(f"    ✓ Válasz OK ({result['total_time']:.2f}s)")
                total_latency += result['total_time']
                if result['first_token_time']:
                    total_first_token += result['first_token_time']

            test_result['steps'].append(step_result)

        test_result['total_time'] = time.time() - test_start

        # Check latency
        if test_result['total_time'] > expected_latency_max:
            print(f"  ⚠️  Latency túllépés: {test_result['total_time']:.2f}s > {expected_latency_max}s")
            test_result['latency_exceeded'] = True
        else:
            print(f"  ✓ Latency OK: {test_result['total_time']:.2f}s")
            test_result['latency_exceeded'] = False

        if test_result['success']:
            print(f"  ✅ Teszt sikeres")
            successful_tests += 1
        else:
            print(f"  ❌ Teszt sikertelen")
            failed_tests += 1

        results.append(test_result)

    # Calculate overall metrics
    success_rate = successful_tests / len(APP_TEST_CASES)
    avg_latency = total_latency / (successful_tests or 1)
    avg_first_token = total_first_token / (successful_tests or 1)

    # Print summary
    print("\n" + "=" * 70)
    print("ÖSSZEGZÉS")
    print("=" * 70)
    print(f"\n📊 Sikeres tesztek: {successful_tests}/{len(APP_TEST_CASES)} ({success_rate*100:.1f}%)")
    print(f"📏 Átlagos válaszidő: {avg_latency:.2f}s")
    print(f"📏 Átlagos első token idő: {avg_first_token:.2f}s")
    print(f"❌ Sikertelen tesztek: {failed_tests}")

    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'test_type': 'APPLICATION_LEVEL',
        'summary': {
            'total_tests': len(APP_TEST_CASES),
            'successful_tests': successful_tests,
            'failed_tests': failed_tests,
            'success_rate': success_rate,
            'avg_latency': avg_latency,
            'avg_first_token': avg_first_token
        },
        'results': results
    }

    os.makedirs('evaluation_results', exist_ok=True)
    output_file = f'evaluation_results/app_evaluation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Eredmények mentve: {output_file}")
    print("=" * 70)

    return output


if __name__ == '__main__':
    evaluate_app()
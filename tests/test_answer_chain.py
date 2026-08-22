import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.answer_chain import generate_answer

TEST_CASES = [
    {
        "query": "What is the warranty on the UltraBlend 3000?",
        "expected_keywords": ["2-year", "2 year", "warranty"],
        "expected_source_title": "UltraBlend 3000 Product Guide",
        "is_answerable": True,
    },
    {
        "query": "How do I schedule maintenance for the UltraBlend 3000?",
        "expected_keywords": ["Support portal", "maintenance request"],
        "expected_source_title": "Maintenance & Support",
        "is_answerable": True,
    },
    {
        "query": "Does the SafeGrill Pro have an auto-shutoff feature?",
        "expected_keywords": ["auto-shutoff", "30 minutes"],
        "expected_source_title": "SafeGrill Pro Manual",
        "is_answerable": True,
    },
    {
        "query": "How many paid leave days do employees get?",
        "expected_keywords": ["18"],
        "expected_source_title": "Employee Leave Policy",
        "is_answerable": True,
    },
    {
        "query": "What is the return / refund window?",
        "expected_keywords": ["30 days", "5"],
        "expected_source_title": "Returns & Refunds Policy",
        "is_answerable": True,
    },
    {
        "query": "Who is the current Prime Minister of Japan?",
        "expected_keywords": [],
        "expected_source_title": None,
        "is_answerable": False,
    },
]


def main():
    print("--- Starting Answer Chain Test ---\n")
    all_tests_passed = True

    for idx, test_case in enumerate(TEST_CASES, start=1):
        query = test_case["query"]
        expected_keywords = test_case["expected_keywords"]
        expected_source = test_case["expected_source_title"]
        is_answerable = test_case["is_answerable"]

        print(f"==================================================")
        print(f"Query {idx}: '{query}'")
        print(f"==================================================")

        result = generate_answer(query)

        answer = result.get("answer", "")
        sources = result.get("sources", [])
        retrieved = result.get("retrieved", [])

        best_score = retrieved[0]["score"] if retrieved else None

        score_str = f"{best_score:.4f}" if best_score is not None else "N/A"
        print(f"Relevance Gate Best Distance Score: {score_str}")
        print(f"\nGenerated Answer:\n{answer}\n")

        print("Retrieved Passages & Scores:")
        for r in retrieved:
            print(
                f"  - [{r['source_title']}] Passage ID: {r['passage_id']} | Score: {r['score']:.4f}"
            )
        print("-" * 50)

        # Assertion Checks
        if not answer:
            print(f"[FAIL] Query {idx}: No answer returned.")
            all_tests_passed = False
            continue

        if is_answerable:
            # Check answer content keywords
            matched_keywords = [
                kw for kw in expected_keywords if kw.lower() in answer.lower()
            ]
            if not matched_keywords:
                print(
                    f"[FAIL] Query {idx}: Answer missing expected keywords {expected_keywords}"
                )
                all_tests_passed = False
            else:
                print(
                    f"[PASS] Answer contains expected keywords: {matched_keywords}"
                )

            # Check sources presence & URL presence
            if not sources:
                print(f"[FAIL] Query {idx}: Expected sources but none found.")
                all_tests_passed = False
            else:
                source_titles = [s["title"] for s in sources]
                if expected_source not in source_titles:
                    print(
                        f"[FAIL] Query {idx}: Expected source '{expected_source}' not in {source_titles}"
                    )
                    all_tests_passed = False
                else:
                    print(
                        f"[PASS] Source title '{expected_source}' present in sources."
                    )

                for s in sources:
                    if not s.get("url"):
                        print(
                            f"[FAIL] Query {idx}: Missing URL for source '{s.get('title')}'"
                        )
                        all_tests_passed = False
                    else:
                        print(
                            f"[PASS] Source URL present: '{s.get('title')}' -> {s.get('url')}"
                        )
        else:
            # Check out-of-domain refusal
            expected_refusal = "I couldn't find that in the site content."
            if expected_refusal not in answer:
                print(
                    f"[FAIL] Query {idx}: Out-of-domain query did not refuse correctly. Got: {answer}"
                )
                all_tests_passed = False
            else:
                print(
                    f"[PASS] Out-of-domain query correctly refused with standard message."
                )

            if sources:
                print(
                    f"[FAIL] Query {idx}: Out-of-domain query returned unexpected sources."
                )
                all_tests_passed = False
            else:
                print("[PASS] Out-of-domain query returned zero sources.")

        print("\n")

    print("==================================================")
    if all_tests_passed:
        print("Answer chain test: PASS")
    else:
        print("Answer chain test: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    main()

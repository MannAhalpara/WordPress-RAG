import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.answer_chain import generate_answer

EVALUATION_QUERIES = [
    {
        "id": 1,
        "query": "What is the warranty on the UltraBlend 3000?",
        "expected_keywords": [["2-year", "2 years"], ["warranty"]],
        "expected_source": "UltraBlend 3000 Product Guide",
        "is_answerable": True,
    },
    {
        "id": 2,
        "query": "How do I schedule maintenance for the UltraBlend 3000?",
        "expected_keywords": [
            ["Support portal"],
            ["maintenance request"],
            ["product name"],
            ["serial number"],
        ],
        "expected_source": "Maintenance & Support",
        "is_answerable": True,
    },
    {
        "id": 3,
        "query": "Does the SafeGrill Pro have an auto-shutoff feature?",
        "expected_keywords": [["auto-shutoff"], ["30 minutes"]],
        "expected_source": "SafeGrill Pro Manual",
        "is_answerable": True,
    },
    {
        "id": 4,
        "query": "How many paid leave days do employees get?",
        "expected_keywords": [["18"]],
        "expected_source": "Employee Leave Policy",
        "is_answerable": True,
    },
    {
        "id": 5,
        "query": "What is the return / refund window?",
        "expected_keywords": [["30 days", "30-day"]],
        "expected_source": "Returns & Refunds Policy",
        "is_answerable": True,
    },
    {
        "id": 6,
        "query": "Who is the current Prime Minister of Japan?",
        "expected_refusal": "I couldn't find that in the site content.",
        "expected_source": None,
        "is_answerable": False,
    },
]


def main():
    all_passed = True

    for item in EVALUATION_QUERIES:
        q_id = item["id"]
        query = item["query"]
        is_answerable = item["is_answerable"]

        result = generate_answer(query)
        answer = result.get("answer", "")
        sources = result.get("sources", [])

        query_pass = True

        if is_answerable:
            # Check expected keywords (groups where at least one option must match)
            for kw_group in item["expected_keywords"]:
                if not any(kw.lower() in answer.lower() for kw in kw_group):
                    query_pass = False

            # Check expected source title
            source_titles = [s["title"] for s in sources]
            if item["expected_source"] not in source_titles:
                query_pass = False
        else:
            # Check refusal string and zero sources
            expected_refusal = item["expected_refusal"].lower()
            if expected_refusal not in answer.lower():
                query_pass = False
            if sources:
                query_pass = False

        if not query_pass:
            all_passed = False

        status_str = "PASS" if query_pass else "FAIL"

        # Split raw answer text from formatted Sources section if present for output display
        if "\n\nSources:\n" in answer:
            answer_text, sources_text = answer.split("\n\nSources:\n", 1)
            sources_display = f"Sources:\n{sources_text}"
        else:
            answer_text = answer
            sources_display = "Sources:\nNone"

        print("==================================================")
        print(f"Query {q_id}:")
        print(query)
        print("\nAnswer:")
        print(answer_text)
        print(f"\n{sources_display}")
        print("\nPASS/FAIL:")
        print(status_str)
        print("==================================================")
        print()

    if all_passed:
        print("FINAL EVALUATION: PASS")
    else:
        print("FINAL EVALUATION: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    main()

import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.retrieval import retrieve_documents_with_scores

TEST_CASES = [
    {
        "query": "What is the warranty on the UltraBlend 3000?",
        "expected_title": "UltraBlend 3000 Product Guide",
    },
    {
        "query": "How do I schedule maintenance for the UltraBlend 3000?",
        "expected_title": "Maintenance & Support",
    },
    {
        "query": "Does the SafeGrill Pro have an auto-shutoff feature?",
        "expected_title": "SafeGrill Pro Manual",
    },
    {
        "query": "How many paid leave days do employees get?",
        "expected_title": "Employee Leave Policy",
    },
    {
        "query": "What is the return / refund window?",
        "expected_title": "Returns & Refunds Policy",
    },
    {
        "query": "Who is the current Prime Minister of Japan?",
        "expected_title": None,  # Out-of-domain query
    },
]

REQUIRED_METADATA_FIELDS = ["post_id", "source_title", "url", "passage_id"]


def main():
    print("--- Starting Retrieval Test ---\n")
    all_tests_passed = True

    for case_num, test_case in enumerate(TEST_CASES, start=1):
        query = test_case["query"]
        expected_title = test_case["expected_title"]

        print(f"==================================================")
        print(f"Query {case_num}: '{query}'")
        print(f"==================================================")

        results = retrieve_documents_with_scores(query, k=3)
        retrieved_titles = []

        for rank, (doc, score) in enumerate(results, start=1):
            metadata = doc.metadata
            post_id = metadata.get("post_id")
            source_title = metadata.get("source_title")
            url = metadata.get("url")
            passage_id = metadata.get("passage_id")

            retrieved_titles.append(source_title)

            print(f"Rank {rank}:")
            print(f"  Cosine Distance: {score:.4f}")
            print(f"  Source Title: {source_title}")
            print(f"  Post ID: {post_id}")
            print(f"  URL: {url}")
            print(f"  Passage ID: {passage_id}")
            print(f"  Text: {doc.page_content}")
            print("  " + "-" * 40)

            # Check metadata fields completeness
            for field in REQUIRED_METADATA_FIELDS:
                if field not in metadata or metadata[field] is None:
                    print(
                        f"  [FAIL] Missing required metadata field '{field}' in Rank {rank}"
                    )
                    all_tests_passed = False

        # Relevance verification
        if expected_title:
            if expected_title in retrieved_titles:
                print(
                    f"\n[PASS] Expected source '{expected_title}' found in top-{len(results)} results."
                )
            else:
                print(
                    f"\n[FAIL] Expected source '{expected_title}' NOT found in top-{len(results)} results. Retrieved: {retrieved_titles}"
                )
                all_tests_passed = False
        else:
            print(
                "\n[INFO] Out-of-domain query: No relevant WordPress site context found in corpus."
            )

        print("\n")

    print("==================================================")
    if all_tests_passed:
        print("Retrieval test: PASS")
    else:
        print("Retrieval test: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    main()

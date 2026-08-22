import os
import sys

# Ensure project root is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.answer_chain import generate_answer


def main():
    print("--- Starting Debug Mode Test ---\n")
    all_tests_passed = True

    # Case 1: In-Domain Query
    in_domain_query = "   What is the warranty on the UltraBlend 3000?   "
    print(f"Testing In-Domain Query: '{in_domain_query}'")

    res_in = generate_answer(in_domain_query)
    debug_in = res_in.get("debug", {})
    retrieved_in = res_in.get("retrieved", [])
    answer_in = res_in.get("answer", "")
    sources_in = res_in.get("sources", [])

    print(
        f"  Normalized Query: '{debug_in.get('normalized_query')}'"
    )
    print(
        f"  Best Cosine Distance: {debug_in.get('best_distance'):.4f}"
    )
    print(f"  Context Sufficient: {debug_in.get('context_sufficient')}")
    print(f"  LLM Invoked: {debug_in.get('llm_invoked')}")

    # Checks for In-Domain Query
    if debug_in.get("normalized_query") != "What is the warranty on the UltraBlend 3000?":
        print("  [FAIL] Query normalization failed.")
        all_tests_passed = False
    else:
        print("  [PASS] Query normalized correctly.")

    if not debug_in.get("context_sufficient"):
        print("  [FAIL] In-domain query context should be marked sufficient.")
        all_tests_passed = False
    else:
        print("  [PASS] Context sufficiency gate PASSED for in-domain query.")

    if not debug_in.get("llm_invoked"):
        print("  [FAIL] In-domain query should invoke LLM.")
        all_tests_passed = False
    else:
        print("  [PASS] LLM invoked for in-domain query.")

    final_prompt_in = debug_in.get("final_prompt")
    if not final_prompt_in or "UltraBlend 3000" not in final_prompt_in:
        print("  [FAIL] Rendered prompt not captured properly.")
        all_tests_passed = False
    else:
        print("  [PASS] Rendered prompt captured with context and question.")

    if not retrieved_in or "passage_id" not in retrieved_in[0]:
        print("  [FAIL] Retrieved passages missing metadata.")
        all_tests_passed = False
    else:
        print("  [PASS] Retrieved passages contain full metadata.")

    if "2-year" not in answer_in.lower() and "warranty" not in answer_in.lower():
        print("  [FAIL] In-domain answer missing expected warranty details.")
        all_tests_passed = False
    else:
        print("  [PASS] In-domain grounded answer produced.")

    if not sources_in:
        print("  [FAIL] In-domain query missing sources.")
        all_tests_passed = False
    else:
        print(f"  [PASS] Sources present ({len(sources_in)} sources).")

    print("\n" + "-" * 50 + "\n")

    # Case 2: Out-Of-Domain Query
    out_domain_query = "Who is the current Prime Minister of Japan?"
    print(f"Testing Out-Of-Domain Query: '{out_domain_query}'")

    res_out = generate_answer(out_domain_query)
    debug_out = res_out.get("debug", {})
    answer_out = res_out.get("answer", "")
    sources_out = res_out.get("sources", [])

    print(
        f"  Normalized Query: '{debug_out.get('normalized_query')}'"
    )
    print(
        f"  Best Cosine Distance: {debug_out.get('best_distance'):.4f}"
    )
    print(f"  Context Sufficient: {debug_out.get('context_sufficient')}")
    print(f"  LLM Invoked: {debug_out.get('llm_invoked')}")

    # Checks for Out-Of-Domain Query
    if debug_out.get("best_distance") <= debug_out.get("distance_threshold"):
        print("  [FAIL] Out-of-domain distance should exceed threshold.")
        all_tests_passed = False
    else:
        print("  [PASS] Best distance correctly exceeds threshold.")

    if debug_out.get("context_sufficient"):
        print("  [FAIL] Out-of-domain context marked sufficient.")
        all_tests_passed = False
    else:
        print("  [PASS] Context sufficiency gate correctly REJECTED out-of-domain query.")

    if debug_out.get("llm_invoked"):
        print("  [FAIL] LLM should NOT be invoked for out-of-domain query.")
        all_tests_passed = False
    else:
        print("  [PASS] LLM correctly NOT invoked for out-of-domain query.")

    if debug_out.get("final_prompt") is not None:
        print("  [FAIL] Final prompt should be None when LLM is not invoked.")
        all_tests_passed = False
    else:
        print("  [PASS] Final prompt is None when LLM is not invoked.")

    expected_refusal = "I couldn't find that in the site content."
    if answer_out != expected_refusal:
        print(f"  [FAIL] Refusal message incorrect. Got: '{answer_out}'")
        all_tests_passed = False
    else:
        print(f"  [PASS] Refusal answer matches expected string exactly.")

    if sources_out:
        print("  [FAIL] Out-of-domain query should have zero sources.")
        all_tests_passed = False
    else:
        print("  [PASS] Zero sources returned for out-of-domain query.")

    print("\n===================================")
    if all_tests_passed:
        print("Debug test: PASS")
    else:
        print("Debug test: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""CLI entry point for the WordPress RAG Q&A system.

Supports interactive chat REPL mode and one-shot CLI commands.
"""

import argparse
import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.answer_chain import generate_answer


def print_debug_output(result: dict):
    """Formats and prints the 6 required debug sections cleanly."""
    debug = result.get("debug", {})
    retrieved = result.get("retrieved", [])
    answer = result.get("answer", "")

    print("=== DEBUG MODE ===")
    print()

    # 1. Normalized Query
    print("1. Normalized Query")
    print(f"   - '{debug.get('normalized_query')}'")
    print()

    # 2. Retrieved Passages
    print("2. Retrieved Passages")
    if not retrieved:
        print("   - No passages retrieved.")
    else:
        for rank, item in enumerate(retrieved, start=1):
            print(f"   Rank {rank}:")
            print(f"     Cosine Distance: {item.get('score'):.4f}")
            print(f"     Source Title: {item.get('source_title')}")
            print(f"     Post ID: {item.get('post_id')}")
            print(f"     URL: {item.get('url')}")
            print(f"     Passage ID: {item.get('passage_id')}")
            print(f"     Text: {item.get('text')}")
            print("     " + "-" * 40)
    print()

    # 3. Relevance Gate
    print("3. Relevance Gate")
    print("   - Metric: Cosine Distance (Lower distance = closer match)")
    best_dist = debug.get("best_distance")
    best_dist_str = f"{best_dist:.4f}" if best_dist is not None else "N/A"
    threshold = debug.get("distance_threshold")
    threshold_str = f"{threshold:.4f}" if threshold is not None else "N/A"
    sufficient = debug.get("context_sufficient")
    sufficient_str = "YES" if sufficient else "NO"

    print(f"   - Best Cosine Distance Score: {best_dist_str}")
    print(f"   - Configured Distance Threshold: {threshold_str}")
    print(f"   - Context Sufficient: {sufficient_str}")
    print()

    # 4. Final Prompt
    print("4. Final Prompt")
    final_prompt = debug.get("final_prompt")
    if final_prompt:
        print("   --- Rendered Prompt Sent to LLM ---")
        print(final_prompt)
        print("   -----------------------------------")
    else:
        print(
            "   [N/A - Prompt not generated because context was insufficient.]"
        )
    print()

    # 5. LLM Decision
    llm_invoked = debug.get("llm_invoked")
    llm_str = "YES" if llm_invoked else "NO"
    print("5. LLM Decision")
    print(f"   - LLM invoked: {llm_str}")
    print()

    # 6. Final Answer
    print("6. Final Answer")
    print(answer)
    print()


def run_interactive_mode(initial_debug: bool = False):
    """Runs the interactive chat REPL session."""
    debug_mode = initial_debug

    print("==================================================")
    print("Welcome to the WordPress Knowledge Assistant")
    print("==================================================")
    print("Ask questions about the WordPress site content.")
    print("Type 'debug' to enable debug mode.")
    print("Type 'exit' or 'quit' to close the application.")
    print("--------------------------------------------------")

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            print("Please enter a valid question or command.")
            continue

        lower_input = user_input.lower()
        if lower_input in ["exit", "quit"]:
            print("Goodbye!")
            break

        if lower_input == "debug":
            debug_mode = not debug_mode
            status = "ON" if debug_mode else "OFF"
            print(f"Debug mode: {status}")
            continue

        result = generate_answer(user_input)

        if debug_mode:
            print_debug_output(result)
        else:
            print("\nAssistant:")
            print(result["answer"])


def main():
    parser = argparse.ArgumentParser(
        description="WordPress RAG Q&A CLI System"
    )
    parser.add_argument(
        "question",
        nargs="?",
        type=str,
        default=None,
        help="Optional question to ask. If omitted, starts interactive chat session.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable detailed debug mode output.",
    )

    args = parser.parse_args()

    if args.question is not None:
        result = generate_answer(args.question)
        if args.debug:
            print_debug_output(result)
        else:
            print(result["answer"])
    else:
        run_interactive_mode(initial_debug=args.debug)


if __name__ == "__main__":
    main()

"""Main entry point: orchestrates extract → review → synthesize pipeline."""

import argparse
import asyncio
import os
import sys

from .config import load_config
from .cost import format_cost_report
from .extract import extract_pr_data
from .prompts import REVIEW_PROMPT_TEMPLATE, build_file_context_section
from .review import fan_out_reviews
from .synthesize import synthesize_reviews


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Multi-model PR review tool",
    )
    parser.add_argument("repo", help="GitHub repo in owner/name format")
    parser.add_argument("pr_number", type=int, help="Pull request number")
    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: <repo>_pull-<number>_<model>.md)",
    )
    parser.add_argument(
        "--context-lines", "-c",
        type=int, default=0, metavar="N",
        help="Include first N lines of each changed file for context (default: off, diff only)",
    )
    return parser.parse_args()


def default_output_name(repo: str, pr_number: int, model: str) -> str:
    """Generate default output filename from repo, PR number, and model."""
    repo_name = repo.split("/")[-1] if "/" in repo else repo
    # Turn "ollama_chat/phi4" into "phi4"
    model_short = model.split("/")[-1] if "/" in model else model
    return f"{repo_name}_pull-{pr_number}_{model_short}.md"


async def main_async() -> None:
    args = parse_args()
    config = load_config()

    # Phase 1: Extract
    pr_data = extract_pr_data(args.repo, args.pr_number)

    # Build review prompt
    file_context_section = build_file_context_section(
        pr_data["files"], args.context_lines
    )
    review_prompt = REVIEW_PROMPT_TEMPLATE.format(
        repo=pr_data["repo"],
        pr_number=pr_data["pr_number"],
        title=pr_data["title"],
        body=pr_data["body"] or "(No PR description provided)",
        diff=pr_data["diff"],
        file_context_section=file_context_section,
    )

    # Rough token estimate (~4 chars per token)
    approx_tokens = len(review_prompt) // 4
    print(f"Review prompt size: ~{approx_tokens:,} tokens ({len(review_prompt):,} chars)", file=sys.stderr)

    # Phase 2: Fan-out reviews
    models = config["review_models"]
    print(f"Sending review to {len(models)} model(s): {', '.join(models)}", file=sys.stderr)
    results = await fan_out_reviews(models, review_prompt, config)

    # Phase 3: Synthesize
    synthesis_model = config["synthesis_model"]
    report, synthesis_usage = await synthesize_reviews(
        results, pr_data, synthesis_model, config
    )

    # Cost report
    review_usages = [(model, usage) for model, _text, usage in results]
    cost_report = format_cost_report(review_usages, synthesis_usage)
    full_report = report + "\n" + cost_report + "\n"

    # Write output
    output_path = args.output or os.path.join(
        "reviews", default_output_name(args.repo, args.pr_number, synthesis_model)
    )
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w") as f:
        f.write(full_report)

    print(f"Review written to {output_path}", file=sys.stderr)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()

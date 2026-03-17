"""Phase 3: Synthesize multiple reviews into a single structured report."""

import sys

import litellm

from .prompts import SYNTHESIS_PROMPT_TEMPLATE, build_reviews_block


async def synthesize_reviews(
    reviews: list[tuple],
    pr_data: dict,
    synthesis_model: str,
    config: dict,
) -> tuple[str, tuple[str, dict]]:
    """Send all reviews to the synthesis model and return the final report.

    Args:
        reviews: list of (model_name, review_text, usage_dict) from fan-out
        pr_data: dict with repo, pr_number, title keys
        synthesis_model: LiteLLM model identifier
        config: config dict with temperature, max_tokens

    Returns:
        (report_text, (model_name, usage_dict))
    """
    review_pairs = [(model, text) for model, text, _usage in reviews]
    reviews_block = build_reviews_block(review_pairs)

    prompt = SYNTHESIS_PROMPT_TEMPLATE.format(
        repo=pr_data["repo"],
        pr_number=pr_data["pr_number"],
        title=pr_data["title"],
        reviews_block=reviews_block,
    )

    print(f"Synthesizing with {synthesis_model}...", file=sys.stderr)

    response = await litellm.acompletion(
        model=synthesis_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=config.get("temperature", 0.3),
        max_tokens=config.get("max_tokens", 4096),
    )

    text = response.choices[0].message.content
    usage = dict(response.usage) if response.usage else {}
    try:
        usage["cost"] = litellm.completion_cost(completion_response=response)
    except Exception:
        usage["cost"] = 0.0

    print(f"  Synthesis complete.", file=sys.stderr)
    return text, (synthesis_model, usage)

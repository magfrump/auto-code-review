"""Cost and token usage reporting."""


def format_cost_report(review_usages: list, synthesis_usage: dict) -> str:
    """Format token counts and costs into a markdown section.

    Args:
        review_usages: list of (model_name, usage_dict) tuples from review phase
        synthesis_usage: (model_name, usage_dict) tuple from synthesis phase
    """
    lines = [
        "",
        "---",
        "",
        "## Cost Report",
        "",
        "| Phase | Model | Prompt Tokens | Completion Tokens | Total Tokens | Cost |",
        "|-------|-------|--------------|-------------------|-------------|------|",
    ]

    total_prompt = 0
    total_completion = 0
    total_cost = 0.0

    for model_name, usage in review_usages:
        prompt_tok = usage.get("prompt_tokens", 0)
        completion_tok = usage.get("completion_tokens", 0)
        total_tok = prompt_tok + completion_tok
        cost = usage.get("cost", 0.0)
        total_prompt += prompt_tok
        total_completion += completion_tok
        total_cost += cost
        lines.append(
            f"| Review | {model_name} | {prompt_tok:,} | {completion_tok:,} | {total_tok:,} | ${cost:.4f} |"
        )

    if synthesis_usage:
        syn_model, syn_usage = synthesis_usage
        prompt_tok = syn_usage.get("prompt_tokens", 0)
        completion_tok = syn_usage.get("completion_tokens", 0)
        total_tok = prompt_tok + completion_tok
        cost = syn_usage.get("cost", 0.0)
        total_prompt += prompt_tok
        total_completion += completion_tok
        total_cost += cost
        lines.append(
            f"| Synthesis | {syn_model} | {prompt_tok:,} | {completion_tok:,} | {total_tok:,} | ${cost:.4f} |"
        )

    grand_total = total_prompt + total_completion
    lines.append(
        f"| **Total** | | **{total_prompt:,}** | **{total_completion:,}** | **{grand_total:,}** | **${total_cost:.4f}** |"
    )

    return "\n".join(lines)

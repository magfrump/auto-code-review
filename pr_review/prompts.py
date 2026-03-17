"""Prompt templates for review and synthesis phases."""

REVIEW_PROMPT_TEMPLATE = """\
You are a senior code reviewer. Review the following pull request carefully.

**Repository:** {repo}
**PR #{pr_number}: {title}**

{body}

---

## Diff

```
{diff}
```

---
{file_context_section}
## Review Instructions

Evaluate this PR along these five dimensions. For each, state your findings \
concisely. If a dimension is not applicable, say so briefly.

1. **Behavioral Changes** — What user-facing behavior changes? Are there \
edge cases or regressions worth verifying?
2. **Prompt & Model Changes** — Does this PR modify LLM prompt text, model \
selection, API parameters, or similar? If so, what is the likely impact?
3. **State Management** — Are there race conditions, stale closures, hook \
dependency issues, or other state-related concerns worth verifying?
4. **API Contract Changes** — Do function signatures, request/response shapes, \
prop interfaces, or data contracts change? Are they backward-compatible?
5. **"Smells Wrong"** — Anything that feels off, looks fragile, or that you're \
uncertain about. Frame as "worth verifying" rather than definitive.

Keep your tone neutral and factual. Frame uncertainties as questions or items \
worth verifying, not accusations.
"""

SYNTHESIS_PROMPT_TEMPLATE = """\
You are synthesizing multiple code reviews of the same pull request into a \
single structured report.

**Repository:** {repo}
**PR #{pr_number}: {title}**

---

## Individual Reviews

{reviews_block}

---

## Your Task

Produce a structured report with exactly these five sections. Use Markdown.

### PR Summary
A brief (2-4 sentence) summary of what this PR does, based on the reviews.

### Consensus Findings
Issues or observations that multiple reviewers agree on. Bullet each finding.

### Disagreements & Uncertainties
Points where reviewers disagree or express uncertainty. For each, quote or \
summarize the conflicting positions and note which reviewer said what. \
This section is the most valuable part of the report — be thorough.

### Prompt & Model Change Report
If the PR touches LLM prompts, model selection, or API parameters, summarize \
the changes and reviewer opinions here. If not applicable, say "No prompt or \
model changes in this PR."

### Questions for PR Author
Concrete questions the author should answer before merge, derived from reviewer \
concerns. Number each question.

Do not add sections beyond these five. Be concise but complete.
"""


def build_file_context_section(files: dict, context_lines: int) -> str:
    """Build the optional file context section for the review prompt.

    Args:
        files: mapping of file_path -> file_content_string
        context_lines: number of lines to include per file (0 = omit section)
    """
    if not files or context_lines <= 0:
        return ""

    parts = []
    for path, content in files.items():
        lines = content.splitlines()
        if len(lines) > context_lines:
            trimmed = "\n".join(lines[:context_lines])
            parts.append(
                f"### `{path}` (first {context_lines} of {len(lines)} lines)\n```\n{trimmed}\n```"
            )
        else:
            parts.append(f"### `{path}`\n```\n{content}\n```")

    file_block = "\n\n".join(parts)
    return f"""
## File Context (trimmed)

{file_block}

---
"""


def build_reviews_block(reviews: list) -> str:
    """Format list of (model_name, review_text) tuples into a prompt block."""
    if not reviews:
        return "(No reviews available)"

    parts = []
    for model_name, review_text in reviews:
        parts.append(f"#### Review by `{model_name}`\n\n{review_text}")
    return "\n\n---\n\n".join(parts)

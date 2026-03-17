# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Multi-model PR review tool that automates the first pass of GitHub PR review. Given a PR, it fans out the diff + full file contents to 2–3 LLMs in parallel, then synthesizes their reviews into a single structured report highlighting consensus findings and — more importantly — disagreements that need human attention.

The developer's background is Python and C++. Projects are heavily AI-assisted and may use unfamiliar languages/libraries, so review prompts should be factual and neutral (never judgmental — frame issues as "worth verifying").

## Architecture (Three-Phase Pipeline)

1. **Extract** — Pull diff and full contents of changed files from GitHub (via `gh` CLI or GitHub API)
2. **Fan-out** — Send identical structured prompts to N models in parallel
3. **Synthesize** — A primary model reads all reviews and produces the final structured Markdown report with consensus/disagreement extraction

## Key Design Decisions

- **Local CLI tool**, not a GitHub Action. Invoked as e.g. `./review-pr.sh <owner/repo> <pr-number>`
- **Model diversity is the point** — disagreement between models is a first-class signal, not noise
- **Default models**: local Ollama (granite4, gemma3n, phi4), but must also support Anthropic, Google Gemini, and OpenRouter APIs from the start
- **Model configuration**: via env vars or config file; must be easy to swap
- **API keys**: stored in `.env.local`
- **Cost tracking**: log approximate token counts and cost per run
- **Output**: Markdown file, default name `<repo-name>_pull-<number>_<primary-model>.md`, overridable with `--output <file>`

## Review Dimensions (Prompt Structure)

Each model evaluates along these axes:
1. Behavioral changes (user-facing impact)
2. Prompt/model changes (LLM prompt text, model selection, API params)
3. State management (race conditions, stale closures, hook dependencies)
4. API contract changes (signatures, request/response shapes, prop interfaces)
5. "Smells wrong" (hunches and uncertainties)

## Output Sections

PR Summary → Consensus Findings → Disagreements & Uncertainties → Prompt & Model Change Report → Questions for PR Author

## Build & Run Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run a review (requires gh CLI authenticated)
./review-pr.sh <owner/repo> <pr-number>
./review-pr.sh <owner/repo> <pr-number> --output custom-name.md

# Or run directly via Python
python -m pr_review.cli <owner/repo> <pr-number>
```

## Configuration

- **Models**: edit `config.json` or set `REVIEW_MODELS=model1,model2` and `SYNTHESIS_MODEL=model`
- **API keys**: copy `.env.local.example` to `.env.local` and fill in keys
- **Ollama**: must be running locally; default base URL is `http://localhost:11434`

## File Structure

```
review-pr.sh          # Bash entry point
config.json           # Default model configuration
.env.local            # API keys (gitignored)
pr_review/
  cli.py              # Arg parsing + orchestration
  config.py           # Config loading
  extract.py          # Phase 1: GitHub data extraction
  prompts.py          # Prompt templates
  review.py           # Phase 2: Parallel LLM fan-out
  synthesize.py       # Phase 3: Synthesis
  cost.py             # Token/cost reporting
```

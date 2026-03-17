# Multi-Model PR Review

Automated first-pass PR review using multiple LLMs. Sends the same structured prompt to 2–3 models in parallel, then synthesizes their responses into a single report that highlights **consensus findings** and — more importantly — **disagreements** that need human attention.

Model diversity is the point: disagreement between models is a first-class signal, not noise.

## Setup

Requires Python 3.10+ and the [GitHub CLI](https://cli.github.com/) (`gh`), authenticated.

```bash
pip install -r requirements.txt
cp .env.local.example .env.local
# Fill in API keys for whichever providers you want to use
```

## Usage

```bash
./review-pr.sh <owner/repo> <pr-number>
./review-pr.sh <owner/repo> <pr-number> --output custom-name.md
```

Reviews are written to the `reviews/` directory by default.

## Configuration

Edit `config.json` to change default models, or override via environment variables:

```bash
REVIEW_MODELS=anthropic/claude-sonnet-4-6,gemini/gemini-3-flash-preview
SYNTHESIS_MODEL=anthropic/claude-sonnet-4-6
```

Supports any model available through [LiteLLM](https://docs.litellm.ai/), including:
- **Anthropic** (Claude) — requires `ANTHROPIC_API_KEY`
- **Google Gemini** — requires `GEMINI_API_KEY`
- **OpenRouter** — requires `OPENROUTER_API_KEY`
- **Ollama** (local) — no key needed, just a running Ollama instance

## How It Works

1. **Extract** — Pulls the diff and full file contents from GitHub via `gh`
2. **Fan-out** — Sends identical structured prompts to N models in parallel (Ollama models run sequentially to avoid memory thrashing)
3. **Synthesize** — A primary model reads all reviews and produces a structured Markdown report

### Review Dimensions

Each model evaluates the PR along five axes:
1. Behavioral changes (user-facing impact)
2. Prompt/model changes (LLM prompt text, model selection, API params)
3. State management (race conditions, stale closures, hook dependencies)
4. API contract changes (signatures, request/response shapes)
5. "Smells wrong" (hunches and uncertainties)

### Output Sections

PR Summary → Consensus Findings → Disagreements & Uncertainties → Prompt & Model Change Report → Questions for PR Author

"""Phase 2: Fan out review prompts to multiple models."""

import asyncio
import sys

import litellm


def _is_ollama(model: str) -> bool:
    return model.startswith("ollama")


async def call_model(
    model: str, prompt: str, config: dict
) -> tuple[str, str, dict]:
    """Call a single model via LiteLLM and return (model, response_text, usage).

    Raises on failure so callers can handle it.
    """
    response = await litellm.acompletion(
        model=model,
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
    return (model, text, usage)


async def _run_sequential(models: list[str], prompt: str, config: dict) -> list:
    """Run models one at a time. Used for Ollama to avoid memory thrashing."""
    results = []
    for model in models:
        try:
            result = await call_model(model, prompt, config)
            results.append(result)
            print(f"  {result[0]} responded.", file=sys.stderr)
        except Exception as e:
            print(f"  Warning: {model} failed: {e}", file=sys.stderr)
    return results


async def _run_parallel(models: list[str], prompt: str, config: dict) -> list:
    """Run models concurrently. Used for API-backed models."""
    tasks = [call_model(model, prompt, config) for model in models]
    raw_results = await asyncio.gather(*tasks, return_exceptions=True)

    results = []
    for model, result in zip(models, raw_results):
        if isinstance(result, Exception):
            print(f"  Warning: {model} failed: {result}", file=sys.stderr)
        else:
            results.append(result)
            print(f"  {result[0]} responded.", file=sys.stderr)
    return results


async def fan_out_reviews(
    models: list[str], prompt: str, config: dict
) -> list[tuple]:
    """Send the review prompt to all models, choosing sequential or parallel.

    Ollama models run sequentially (one model loaded at a time).
    API-backed models run in parallel.
    Returns list of (model_name, response_text, usage_dict) for successful calls.
    Raises RuntimeError if all models fail.
    """
    ollama_models = [m for m in models if _is_ollama(m)]
    api_models = [m for m in models if not _is_ollama(m)]

    successes = []

    if ollama_models:
        mode = "sequentially" if len(ollama_models) > 1 else ""
        print(f"  Running {len(ollama_models)} Ollama model(s) {mode}...".rstrip(), file=sys.stderr)
        successes.extend(await _run_sequential(ollama_models, prompt, config))

    if api_models:
        print(f"  Running {len(api_models)} API model(s) in parallel...", file=sys.stderr)
        successes.extend(await _run_parallel(api_models, prompt, config))

    if not successes:
        raise RuntimeError("All review models failed. Cannot proceed.")

    return successes

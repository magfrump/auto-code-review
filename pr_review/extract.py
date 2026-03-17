"""Phase 1: Extract PR data from GitHub via the gh CLI."""

import json
import subprocess
import sys
from base64 import b64decode


def _run_gh(args: list[str]) -> str:
    """Run a gh CLI command and return stdout. Exits on failure."""
    result = subprocess.run(
        ["gh"] + args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"gh command failed: gh {' '.join(args)}", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        sys.exit(1)
    return result.stdout


def get_pr_metadata(repo: str, pr_number: int) -> dict:
    """Fetch PR title, body, changed file list, and branch refs."""
    raw = _run_gh([
        "pr", "view", str(pr_number),
        "--repo", repo,
        "--json", "title,body,files,baseRefName,headRefName",
    ])
    return json.loads(raw)


def get_pr_diff(repo: str, pr_number: int) -> str:
    """Fetch the plain-text diff for a PR."""
    return _run_gh([
        "pr", "diff", str(pr_number),
        "--repo", repo,
        "--color", "never",
    ])


def get_file_contents(repo: str, ref: str, file_paths: list[str]) -> dict:
    """Fetch the full contents of each file from the head branch.

    Returns a dict mapping file_path -> content_string.
    Files that fail to fetch (e.g. deleted files) are skipped with a warning.
    """
    contents = {}
    for path in file_paths:
        try:
            raw = _run_gh([
                "api",
                f"repos/{repo}/contents/{path}",
                "--jq", ".content",
                "-H", "Accept: application/vnd.github.v3+json",
                "--method", "GET",
                "-f", f"ref={ref}",
            ])
            # GitHub API returns base64-encoded content
            decoded = b64decode(raw.strip()).decode("utf-8", errors="replace")
            contents[path] = decoded
        except SystemExit:
            # _run_gh calls sys.exit on failure; catch and skip
            print(f"  Warning: could not fetch {path} (may be deleted)", file=sys.stderr)
    return contents


def extract_pr_data(repo: str, pr_number: int) -> dict:
    """Orchestrate full PR data extraction.

    Returns dict with keys: repo, pr_number, title, body, diff, files
    """
    print(f"Extracting PR data for {repo}#{pr_number}...", file=sys.stderr)

    metadata = get_pr_metadata(repo, pr_number)
    diff = get_pr_diff(repo, pr_number)

    file_paths = [f["path"] for f in metadata.get("files", [])]
    head_ref = metadata.get("headRefName", "HEAD")

    print(f"  Fetching contents of {len(file_paths)} changed file(s)...", file=sys.stderr)
    files = get_file_contents(repo, head_ref, file_paths)

    return {
        "repo": repo,
        "pr_number": pr_number,
        "title": metadata.get("title", ""),
        "body": metadata.get("body", ""),
        "diff": diff,
        "files": files,
    }

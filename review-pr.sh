#!/usr/bin/env bash
# Thin wrapper to invoke the PR review tool.
# Usage: ./review-pr.sh <owner/repo> <pr-number> [--output <file>]

set -euo pipefail

# Check prerequisites
if ! command -v gh &>/dev/null; then
    echo "Error: gh CLI is not installed. Install from https://cli.github.com/" >&2
    exit 1
fi

if ! command -v python3 &>/dev/null; then
    echo "Error: python3 is not installed." >&2
    exit 1
fi

if [ $# -lt 2 ] && [[ "${1:-}" != "--help" ]] && [[ "${1:-}" != "-h" ]]; then
    echo "Usage: $0 <owner/repo> <pr-number> [--output <file>]" >&2
    exit 1
fi

# Run from the script's directory so config.json and .env.local are found
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

python3 -m pr_review.cli "$@"

# Contributing

Thanks for helping improve SpotLightGuard. Contributions should be focused, documented, and safe to run locally.

## Setup

1. Use Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Run `python -m pip install -e ".[dev]"`.
4. Run `python -m pytest` and `spotlightguard scan --mock` before opening a pull request.

## Pull requests

- Explain the problem and the change in the PR description.
- Include or update tests for behavior changes.
- Keep payload examples clearly labeled as test cases and avoid real secrets or personal data.
- Do not claim that heuristic scores prove a model is secure.
- Keep dependencies small and justify new runtime dependencies.

## Reporting issues

For security-sensitive reports, follow [SECURITY.md](SECURITY.md) rather than posting exploit details publicly.

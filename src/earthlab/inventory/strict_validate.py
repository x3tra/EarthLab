"""Run the shared crop inventory validator through its compatibility entry point.

Run ``uv run --frozen python src/earthlab/inventory/strict_validate.py``
from the repository root. Reports inventory counts and exits nonzero if
profile, index or source validation fails.
"""

if __package__:
    from .validate_profiles import main
else:
    from validate_profiles import main

if __name__ == "__main__":
    raise SystemExit(main())

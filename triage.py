# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
"""Compatibility entry point for python triage.py."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SCRIPTS_FOLDER = PROJECT_ROOT / "scripts"
if str(SCRIPTS_FOLDER) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_FOLDER))

import triage  # noqa: E402


if __name__ == "__main__":
    triage.main()

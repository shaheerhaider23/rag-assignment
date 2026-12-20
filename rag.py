# Name: Syed Shaheer Haider   Roll no: TRN-2026-000343   Date: 2026-12-20
"""Root entry point. The implementation lives in src/rag.py."""
import sys
import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_FOLDER = PROJECT_ROOT / "src"
CORE_PATH = SRC_FOLDER / "rag.py"
SPEC = importlib.util.spec_from_file_location("rag_core", CORE_PATH)
CORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CORE)

for name, value in vars(CORE).items():
    if not name.startswith("__"):
        globals()[name] = value


if __name__ == "__main__":
    main()

"""Let a solution import the chapter code: vol5/ goes first on sys.path."""
import sys
from pathlib import Path

V5 = Path(__file__).resolve().parents[1]
if str(V5) not in sys.path:
    sys.path.insert(0, str(V5))

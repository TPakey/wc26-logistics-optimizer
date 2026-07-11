"""WC-Test-Quarantäne: nur dieses Verzeichnis ist testpaths (pytest.ini).
Hält src/ im Pfad, unabhängig von tests/ (MLB-Alt)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

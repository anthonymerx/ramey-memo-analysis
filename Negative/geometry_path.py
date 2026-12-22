"""Make the modules of the first study and the follow-up importable."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT/"Replication"), str(ROOT/"Followup")]

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("v4-0.912", "baseline-0.924"):
    sys.path.insert(0, os.path.join(ROOT, "solution", "code", sub))

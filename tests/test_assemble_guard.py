import os
import subprocess
import sys

import pytest

pytest.importorskip("polars")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = [os.path.join(ROOT, "solution", "code", d, "assemble_submission.py")
           for d in ("baseline-0.924", "v4-0.912")]


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("value", ["Country", "country+1-1", "1to1"])
def test_unknown_postproc_aborts_before_reading_data(tmp_path, script, value):
    # A typo used to fall through to the plain country filter and silently write
    # a different matching_results.tsv than the one asked for.
    env = {**os.environ, "POSTPROC": value, "OUTDIR": str(tmp_path / "out"), "OUTD": str(tmp_path)}
    proc = subprocess.run([sys.executable, script], env=env, capture_output=True, text=True, timeout=120)
    assert proc.returncode != 0
    assert "ABORT: POSTPROC" in proc.stderr

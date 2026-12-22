import numpy as np
import pytest

pytest.importorskip("rapidfuzz")

import features  # noqa: E402


def test_feature_contract():
    assert features.FEATS == features.OLD + features.NEW
    assert features.NF == len(features.FEATS) == 36
    assert len(set(features.FEATS)) == 36


def test_normalisation_helpers():
    assert features.n2("Acme, Inc.!  ") == "ACME INC"
    assert features.n2(None) == ""
    assert features.strip2("ACME INC") == "ACME"
    assert features.foldp("CAFÉ") == "CAFE"
    assert [features.sclass(s) for s in ("ACME", "CAFÉ", "東京")] == [0, 1, 2]


def test_identical_records_hit_exact_features():
    x = features.featurize("Acme Corp", "ACME CORP.", "12 Main St 90210", "12 main st 90210", "US", "US")
    f = dict(zip(features.FEATS, x.tolist(), strict=True))
    assert x.dtype == np.float32 and x.shape == (36,)
    for name in ("nratio", "nexact", "nexact_suf", "addr_exact", "country_eq", "n_jw", "lognum_sim"):
        assert f[name] == pytest.approx(1.0), name
    assert f["addr_missing"] == 0.0 and f["lendiff"] == 0.0


def test_unrelated_and_missing_inputs():
    x = features.featurize("Acme", "Zenith Holdings", None, "", "US", "FR")
    f = dict(zip(features.FEATS, x.tolist(), strict=True))
    assert np.isfinite(x).all()
    assert f["nexact"] == 0.0 and f["country_eq"] == 0.0 and f["addr_missing"] == 1.0
    assert all(0.0 <= v <= 2.0 for v in x.tolist())

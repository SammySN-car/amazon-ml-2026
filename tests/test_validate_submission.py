from validate_submission import validate


def _write(path, rows):
    path.write_text("".join(r + "\n" for r in rows), encoding="utf-8")
    return str(path)


def _test_dir(tmp_path):
    d = tmp_path / "test"
    d.mkdir()
    _write(d / "test_source1.tsv", ["entity_id\tname", "S1-1\ta", "S1-2\tb"])
    _write(d / "test_source2.tsv", ["entity_id\tname", "S2-1\tx"])
    _write(d / "test_source3.tsv", ["entity_id\tname", "S3-1\ty"])
    return str(d)


def test_valid_submission_passes(tmp_path):
    test_dir = _test_dir(tmp_path)
    m = _write(tmp_path / "m.tsv", ["source1_entity_id\tmatched_entity_ids", "S1-1\tS2-1", "S1-2\t"])
    c = _write(tmp_path / "c.tsv", ["source1_entity_id\tcandidate_entity_ids", "S1-1\tS2-1,S3-1", "S1-2\t"])
    errors, warnings = validate(m, c, test_dir, check_ids=True)
    assert errors == [] and warnings == []


def test_formatting_errors_are_reported(tmp_path):
    test_dir = _test_dir(tmp_path)
    m = _write(tmp_path / "m.tsv", ["source1_entity_id\tmatched_entity_ids",
                                    "S1-1\tS2-1,S2-1,S1-2,X-9", "S1-1\t", "S1-9\tS3-404"])
    errors, _ = validate(m, None, test_dir, check_ids=True)
    text = "\n".join(errors)
    for needle in ("duplicate source1_entity_id", "repeated ID", "self-matches", "S2-/S3- prefix",
                   "not in the test", "missing: S1-2", "not in the test set: S1-9"):
        assert needle in text, needle


def test_csv_header_is_rejected(tmp_path):
    m = _write(tmp_path / "m.tsv", ["source1_entity_id,matched_entity_ids", "S1-1,S2-1"])
    errors, _ = validate(m, None, _test_dir(tmp_path))
    assert any("COMMA-separated" in e for e in errors)

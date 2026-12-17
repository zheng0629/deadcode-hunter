"""Regression tests for combining results from the language scanners."""

import sys
from unittest.mock import patch

from deadcode_hunter import scanner_java, scanner_typescript
from deadcode_hunter.pipeline import run


def test_auto_scan_keeps_symbol_ids_unique_across_languages(tmp_path):
    (tmp_path / "sample.py").write_text(
        "def called():\n    return 1\n\ncalled()\n\ndef unused():\n    return 2\n"
    )
    (tmp_path / "Example.java").write_text("class Example { void unused() {} }\n")
    (tmp_path / "sample.ts").write_text("function unused() { return 3; }\n")

    candidates = run(tmp_path)
    ids = [candidate.symbol.sid for candidate in candidates]
    paths = {candidate.symbol.file for candidate in candidates}

    assert paths == {"sample.py", "Example.java", "sample.ts"}
    assert len(ids) == len(set(ids))
    assert "sample.called" not in {candidate.symbol.qualname for candidate in candidates}


def test_auto_scan_python_only_without_optional_extras(tmp_path):
    (tmp_path / "sample.py").write_text("def unused():\n    return 2\n")
    missing = {
        "tree_sitter": None,
        "tree_sitter_java": None,
        "tree_sitter_typescript": None,
        "tree_sitter_javascript": None,
    }
    scanner_java._PARSER = None
    scanner_typescript._PARSERS.clear()
    try:
        with patch.dict(sys.modules, missing):
            candidates = run(tmp_path)
    finally:
        scanner_java._PARSER = None
        scanner_typescript._PARSERS.clear()

    assert {candidate.symbol.qualname for candidate in candidates} == {"sample.unused"}

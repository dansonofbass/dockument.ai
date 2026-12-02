import ast
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from evaluation.scripts.reuse_inference import RemoveNormalization


def test_cache_migration_guard_only_ignores_expected_normalization():
    old = ast.parse('value = normalize(quote)')
    allowed = ast.parse('value = normalize_value(category["name"], quote)')
    assert ast.dump(old) == ast.dump(RemoveNormalization().visit(allowed))
    changed = ast.parse('value = normalize_value(category["name"], quote); quotes = []')
    assert ast.dump(old) != ast.dump(RemoveNormalization().visit(changed))
    with pytest.raises(AssertionError):
        RemoveNormalization().visit(ast.parse('value = normalize_value("wrong", quote)'))

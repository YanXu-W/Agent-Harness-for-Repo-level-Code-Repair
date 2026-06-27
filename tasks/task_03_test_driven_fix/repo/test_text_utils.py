from text_utils import normalize_whitespace


def test_normalize_multiple_spaces():
    assert normalize_whitespace("a    b") == "a b"


def test_normalize_tabs_newlines():
    assert normalize_whitespace("a\t\nb") == "a b"


def test_strip_edges():
    assert normalize_whitespace("  hello   world  ") == "hello world"
from src.fetch import safe_get


def test_safe_get_returns_default_on_missing_key():
    assert safe_get({"a": 1}, "b") == "N/A"


def test_safe_get_returns_default_on_none_dict():
    assert safe_get(None, "anything") == "N/A"


def test_safe_get_returns_default_on_none_value():
    assert safe_get({"a": None}, "a") == "N/A"


def test_safe_get_returns_default_on_empty_string():
    assert safe_get({"a": ""}, "a") == "N/A"


def test_safe_get_returns_value_when_present():
    assert safe_get({"a": 42}, "a") == 42


def test_safe_get_custom_default():
    assert safe_get({}, "x", default=0) == 0

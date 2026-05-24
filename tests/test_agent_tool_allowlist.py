"""Tests for agent-tool-allowlist."""

from __future__ import annotations

import pytest

from agent_tool_allowlist import ToolAllowlist, ToolNotAllowedError

# ---------------------------------------------------------------------------
# Construction
# ---------------------------------------------------------------------------


def test_empty_list_denies_all():
    al = ToolAllowlist([])
    assert al.is_allowed("search") is False


def test_none_allows_all():
    al = ToolAllowlist(None)
    assert al.is_allowed("anything") is True
    assert al.is_allowed("delete_prod_database") is True


def test_default_none_allows_all():
    al = ToolAllowlist()
    assert al.is_allowed("tool") is True


def test_explicit_list():
    al = ToolAllowlist(["search", "calculator"])
    assert al.is_allowed("search") is True
    assert al.is_allowed("calculator") is True
    assert al.is_allowed("delete") is False


# ---------------------------------------------------------------------------
# Factory helpers
# ---------------------------------------------------------------------------


def test_allow_all_factory():
    al = ToolAllowlist.allow_all()
    assert al.is_allowed("anything") is True
    assert al._patterns is None


def test_deny_all_factory():
    al = ToolAllowlist.deny_all()
    assert al.is_allowed("anything") is False
    assert al._patterns == []


# ---------------------------------------------------------------------------
# is_allowed — exact match
# ---------------------------------------------------------------------------


def test_exact_match_allowed():
    al = ToolAllowlist(["search"])
    assert al.is_allowed("search") is True


def test_exact_miss():
    al = ToolAllowlist(["search"])
    assert al.is_allowed("Search") is False  # case-sensitive


def test_case_sensitive():
    al = ToolAllowlist(["Calculator"])
    assert al.is_allowed("calculator") is False
    assert al.is_allowed("Calculator") is True


# ---------------------------------------------------------------------------
# is_allowed — glob patterns
# ---------------------------------------------------------------------------


def test_glob_star_prefix():
    al = ToolAllowlist(["read_*"])
    assert al.is_allowed("read_file") is True
    assert al.is_allowed("read_db") is True
    assert al.is_allowed("write_file") is False


def test_glob_star_suffix():
    al = ToolAllowlist(["*_search"])
    assert al.is_allowed("web_search") is True
    assert al.is_allowed("file_search") is True
    assert al.is_allowed("web_browse") is False


def test_glob_star_matches_all():
    al = ToolAllowlist(["*"])
    assert al.is_allowed("anything") is True
    assert al.is_allowed("delete_prod") is True


def test_glob_question_mark():
    al = ToolAllowlist(["tool?"])
    assert al.is_allowed("tool1") is True
    assert al.is_allowed("tool22") is False  # ? matches exactly one char


def test_mixed_exact_and_glob():
    al = ToolAllowlist(["search", "read_*"])
    assert al.is_allowed("search") is True
    assert al.is_allowed("read_file") is True
    assert al.is_allowed("write_file") is False


# ---------------------------------------------------------------------------
# check
# ---------------------------------------------------------------------------


def test_check_allowed_no_exception():
    al = ToolAllowlist(["search"])
    al.check("search")  # should not raise


def test_check_denied_raises():
    al = ToolAllowlist(["search"])
    with pytest.raises(ToolNotAllowedError):
        al.check("delete")


def test_check_error_has_tool_name():
    al = ToolAllowlist(["search"])
    with pytest.raises(ToolNotAllowedError) as exc_info:
        al.check("delete")
    assert exc_info.value.tool_name == "delete"


def test_check_error_has_allowed_patterns():
    al = ToolAllowlist(["search", "read_*"])
    with pytest.raises(ToolNotAllowedError) as exc_info:
        al.check("delete")
    assert "search" in exc_info.value.allowed_patterns
    assert "read_*" in exc_info.value.allowed_patterns


def test_check_allow_all_never_raises():
    al = ToolAllowlist.allow_all()
    al.check("delete_everything")  # must not raise


# ---------------------------------------------------------------------------
# allow / deny mutation
# ---------------------------------------------------------------------------


def test_allow_adds_pattern():
    al = ToolAllowlist(["search"])
    al.allow("calculator")
    assert al.is_allowed("calculator") is True


def test_allow_duplicate_noop():
    al = ToolAllowlist(["search"])
    al.allow("search")
    assert len(al) == 1


def test_allow_on_none_converts_to_explicit():
    al = ToolAllowlist(None)
    al.allow("search")
    assert al._patterns == ["search"]
    assert al.is_allowed("search") is True
    assert al.is_allowed("other") is False  # now explicit


def test_deny_removes_pattern():
    al = ToolAllowlist(["search", "calculator"])
    al.deny("search")
    assert al.is_allowed("search") is False
    assert al.is_allowed("calculator") is True


def test_deny_missing_pattern_noop():
    al = ToolAllowlist(["search"])
    al.deny("nope")  # should not raise
    assert len(al) == 1


def test_deny_on_none_noop():
    al = ToolAllowlist(None)
    al.deny("search")  # no-op on allow-all
    assert al._patterns is None


# ---------------------------------------------------------------------------
# Collection interface
# ---------------------------------------------------------------------------


def test_contains_allowed():
    al = ToolAllowlist(["search"])
    assert "search" in al


def test_contains_denied():
    al = ToolAllowlist(["search"])
    assert "delete" not in al


def test_contains_glob():
    al = ToolAllowlist(["read_*"])
    assert "read_file" in al
    assert "write_file" not in al


def test_contains_non_string_false():
    al = ToolAllowlist(["search"])
    assert 123 not in al  # type: ignore[operator]


def test_len_explicit():
    al = ToolAllowlist(["a", "b", "c"])
    assert len(al) == 3


def test_len_none():
    al = ToolAllowlist(None)
    assert len(al) == 0


def test_len_empty():
    al = ToolAllowlist([])
    assert len(al) == 0


# ---------------------------------------------------------------------------
# ToolNotAllowedError
# ---------------------------------------------------------------------------


def test_error_str_contains_tool_name():
    err = ToolNotAllowedError("delete", ["search", "read_*"])
    s = str(err)
    assert "delete" in s


def test_error_str_contains_patterns():
    err = ToolNotAllowedError("delete", ["search"])
    s = str(err)
    assert "search" in s


def test_error_is_exception():
    err = ToolNotAllowedError("x", [])
    assert isinstance(err, Exception)


def test_error_patterns_copy():
    patterns = ["a", "b"]
    err = ToolNotAllowedError("x", patterns)
    patterns.append("c")
    assert "c" not in err.allowed_patterns


# ---------------------------------------------------------------------------
# to_list / from_list
# ---------------------------------------------------------------------------


def test_to_list_explicit():
    al = ToolAllowlist(["search", "read_*"])
    lst = al.to_list()
    assert lst == ["search", "read_*"]


def test_to_list_is_copy():
    al = ToolAllowlist(["search"])
    lst = al.to_list()
    lst.append("extra")
    assert len(al) == 1


def test_to_list_none():
    al = ToolAllowlist(None)
    assert al.to_list() is None


def test_from_list():
    al = ToolAllowlist.from_list(["search", "calc*"])
    assert al.is_allowed("search") is True
    assert al.is_allowed("calculator") is True
    assert al.is_allowed("delete") is False


def test_from_list_none():
    al = ToolAllowlist.from_list(None)
    assert al.is_allowed("anything") is True


def test_roundtrip():
    al = ToolAllowlist(["search", "read_*"])
    al2 = ToolAllowlist.from_list(al.to_list())
    assert al2.is_allowed("search") == al.is_allowed("search")
    assert al2.is_allowed("read_file") == al.is_allowed("read_file")
    assert al2.is_allowed("delete") == al.is_allowed("delete")


# ---------------------------------------------------------------------------
# repr
# ---------------------------------------------------------------------------


def test_repr_allow_all():
    al = ToolAllowlist.allow_all()
    assert "allow_all=True" in repr(al)


def test_repr_with_patterns():
    al = ToolAllowlist(["search"])
    assert "search" in repr(al)

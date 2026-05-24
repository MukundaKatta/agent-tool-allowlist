"""Tool-name allowlist with fnmatch glob patterns.

A :class:`ToolAllowlist` holds a list of allowed tool-name *patterns*.
Each pattern is matched with :func:`fnmatch.fnmatch`, so plain names match
exactly and wildcards (``*``, ``?``, ``[...]``) work as expected.

Instantiate with ``None`` to create an "allow everything" sentinel::

    ToolAllowlist(None)           # allow all — no restrictions
    ToolAllowlist([])             # deny all — nothing allowed
    ToolAllowlist(["search"])     # exact match only
    ToolAllowlist(["read_*"])     # fnmatch glob
    ToolAllowlist(["*"])          # allow all via glob
"""

from __future__ import annotations

import fnmatch


class ToolNotAllowedError(Exception):
    """Raised when a tool name is not in the allowlist.

    Attributes:
        tool_name: The tool that was denied.
        allowed_patterns: The patterns configured in the allowlist at the
            time of the check.
    """

    def __init__(self, tool_name: str, allowed_patterns: list[str]) -> None:
        self.tool_name = tool_name
        self.allowed_patterns = list(allowed_patterns)
        super().__init__(str(self))

    def __str__(self) -> str:
        return (
            f"Tool {self.tool_name!r} is not in the allowlist. "
            f"Allowed patterns: {self.allowed_patterns}"
        )


class ToolAllowlist:
    """Allowlist of permitted tool-name patterns.

    Patterns are matched with :func:`fnmatch.fnmatch` (case-sensitive on
    all platforms).  The special value ``None`` means "allow everything"
    (no restrictions).

    Args:
        patterns: List of allowed patterns (exact names or ``fnmatch``
            globs), or ``None`` to allow all tools.

    Example::

        al = ToolAllowlist(["search", "read_*"])
        al.check("search")      # OK
        al.check("read_file")   # OK — glob match
        al.check("write_file")  # raises ToolNotAllowedError
    """

    def __init__(self, patterns: list[str] | None = None) -> None:
        # None = allow everything; [] = deny everything
        self._patterns: list[str] | None = list(patterns) if patterns is not None else None

    # ------------------------------------------------------------------
    # Factory helpers
    # ------------------------------------------------------------------

    @classmethod
    def allow_all(cls) -> ToolAllowlist:
        """Create an allowlist that permits every tool name."""
        return cls(None)

    @classmethod
    def deny_all(cls) -> ToolAllowlist:
        """Create an allowlist that denies every tool name."""
        return cls([])

    # ------------------------------------------------------------------
    # Core interface
    # ------------------------------------------------------------------

    def is_allowed(self, tool_name: str) -> bool:
        """Return ``True`` if *tool_name* matches any pattern.

        When no patterns are configured (``None``), always returns ``True``.

        Args:
            tool_name: Name to test.

        Returns:
            ``True`` if allowed.
        """
        if self._patterns is None:
            return True
        return any(fnmatch.fnmatch(tool_name, p) for p in self._patterns)

    def check(self, tool_name: str) -> None:
        """Raise :exc:`ToolNotAllowedError` if *tool_name* is not allowed.

        Args:
            tool_name: Name to check.

        Raises:
            ToolNotAllowedError: If *tool_name* does not match any pattern.
        """
        if not self.is_allowed(tool_name):
            raise ToolNotAllowedError(tool_name, self._patterns or [])

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def allow(self, pattern: str) -> None:
        """Add *pattern* to the allowlist.

        If the allowlist is currently ``None`` (allow-all), calling this
        switches it to an explicit list containing only *pattern*.

        Args:
            pattern: Exact name or ``fnmatch`` glob to add.
        """
        if self._patterns is None:
            self._patterns = [pattern]
        elif pattern not in self._patterns:
            self._patterns.append(pattern)

    def deny(self, pattern: str) -> None:
        """Remove *pattern* from the allowlist.

        No-op if *pattern* is not present.  Does not affect the allow-all
        (``None``) state — call :meth:`deny` only on an explicit list.

        Args:
            pattern: Pattern to remove.
        """
        if self._patterns is not None:
            self._patterns = [p for p in self._patterns if p != pattern]

    # ------------------------------------------------------------------
    # Collection interface
    # ------------------------------------------------------------------

    def __contains__(self, tool_name: object) -> bool:
        """``True`` if *tool_name* is allowed (same as :meth:`is_allowed`)."""
        if not isinstance(tool_name, str):
            return False
        return self.is_allowed(tool_name)

    def __len__(self) -> int:
        """Number of patterns registered; 0 when the list is ``None``."""
        return len(self._patterns) if self._patterns is not None else 0

    def __repr__(self) -> str:
        if self._patterns is None:
            return "ToolAllowlist(allow_all=True)"
        return f"ToolAllowlist(patterns={self._patterns!r})"

    def patterns(self) -> list[str] | None:
        """Return a copy of the pattern list, or ``None`` for allow-all."""
        return list(self._patterns) if self._patterns is not None else None

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_list(self) -> list[str] | None:
        """Return the raw pattern list (or ``None`` for allow-all).

        Returns:
            List copy of the configured patterns, or ``None``.
        """
        return list(self._patterns) if self._patterns is not None else None

    @classmethod
    def from_list(cls, patterns: list[str] | None) -> ToolAllowlist:
        """Restore from a plain list (inverse of :meth:`to_list`).

        Args:
            patterns: List of patterns, or ``None`` for allow-all.

        Returns:
            :class:`ToolAllowlist`.
        """
        return cls(patterns)

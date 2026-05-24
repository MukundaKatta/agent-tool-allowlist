"""agent-tool-allowlist: guard agent tool calls against a name allowlist.

A :class:`ToolAllowlist` holds a set of allowed tool-name patterns (exact
names or ``fnmatch`` globs).  Call :meth:`~ToolAllowlist.check` before
invoking any tool; it raises :exc:`ToolNotAllowedError` for anything not on
the list.  Useful for sandboxing agents to a safe subset of available tools.

Quick start::

    from agent_tool_allowlist import ToolAllowlist, ToolNotAllowedError

    allowlist = ToolAllowlist(["search", "calculator", "read_*"])

    allowlist.is_allowed("search")       # True
    allowlist.is_allowed("read_file")    # True — glob match
    allowlist.is_allowed("delete_file")  # False

    allowlist.check("search")            # OK, no exception
    allowlist.check("delete_file")       # raises ToolNotAllowedError
"""

from .core import ToolAllowlist, ToolNotAllowedError

__all__ = ["ToolAllowlist", "ToolNotAllowedError"]
__version__ = "0.1.0"

# agent-tool-allowlist

Guard agent tool calls against a name allowlist with `fnmatch` glob patterns.

Zero dependencies. Call `check()` before invoking any tool — it raises `ToolNotAllowedError` for anything not on the list.

## Install

```bash
pip install agent-tool-allowlist
```

## Quick start

```python
from agent_tool_allowlist import ToolAllowlist, ToolNotAllowedError

al = ToolAllowlist(["search", "calculator", "read_*"])

al.is_allowed("search")       # True
al.is_allowed("read_file")    # True — glob match
al.is_allowed("delete_file")  # False

al.check("search")            # OK, no exception
al.check("delete_file")       # raises ToolNotAllowedError
```

## Patterns

Patterns are matched with Python's `fnmatch.fnmatch` (case-sensitive):

| Pattern | Matches |
|---|---|
| `"search"` | exactly `"search"` |
| `"read_*"` | `"read_file"`, `"read_db"`, ... |
| `"*_search"` | `"web_search"`, `"file_search"`, ... |
| `"tool?"` | `"tool1"`, `"toolA"` (exactly one char) |
| `"*"` | anything |

## Allow-all / deny-all

```python
ToolAllowlist(None)            # allow everything (no restrictions)
ToolAllowlist([])              # deny everything
ToolAllowlist.allow_all()      # factory — allow all
ToolAllowlist.deny_all()       # factory — deny all
```

## Mutation

```python
al.allow("write_*")            # add a pattern
al.deny("calculator")          # remove a pattern
```

## `__contains__`

```python
"read_file" in al              # True — is_allowed check
```

## Serialisation

```python
lst = al.to_list()             # list[str] | None
al2 = ToolAllowlist.from_list(lst)
```

## `ToolNotAllowedError`

```python
err.tool_name          # the denied tool name
err.allowed_patterns   # the allowlist patterns at time of check
```

## License

MIT

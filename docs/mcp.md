# MCP Server

> MCP support is available since v1.3.0.

The package includes a local [Model Context Protocol](https://modelcontextprotocol.io)
server, so AI clients such as Claude Desktop, Claude Code, and Cursor can
search public Divar listings as tools.

The server runs on the user's own machine over stdio: the MCP client
launches it as a subprocess and talks to it with JSON-RPC. There is no
hosted service, and requests to Divar are made from the user's machine.

Only public, read-only data is exposed. Authorization, contact details,
and bookmarks are intentionally **not** available as MCP tools.

## Installation

Install with the `mcp` extra:

```bash
pip install "git+https://github.com/amirfabo/divar.git#egg=divar[mcp]"
```

This provides the `divar-mcp` command. Library-only users do not need the
extra and do not install the MCP SDK.

## Claude Desktop

Add to `claude_desktop_config.json`
(macOS: `~/Library/Application Support/Claude/`,
Windows: `%APPDATA%\Claude\`), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "divar": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/amirfabo/divar[mcp]", "divar-mcp"]
    }
  }
}
```

## Cursor

Add the same block to `~/.cursor/mcp.json` (all projects) or
`.cursor/mcp.json` in a project, then enable the server under
Customize → MCPs.

## Claude Code

```bash
claude mcp add divar -- uvx --from "git+https://github.com/amirfabo/divar[mcp]" divar-mcp
```

## Tools

### search_posts

Search public posts. Equivalent to `Client.get_posts()`.

| Name | Type | Description |
|---|---|---|
| `city` | `str \| None` | City name in Persian (e.g. `کرج`) or English slug (e.g. `karaj`). Default is Tehran. |
| `place_id` | `int \| None` | Place identifier from `list_places`. Takes precedence over `city`. |
| `category` | `str` | Category slug, e.g. `cars`. Default is `ROOT` (all categories). |
| `limit` | `int` | Maximum posts to return, clamped to 1–50. Default is 10. |

Returns the resolved place, the category, and a list of post previews
(`token`, `title`, `url`, `city`, `district`, `description`,
`image_count`, `thumbnail_url`, `has_chat`, `is_shop`), based on the
[Post](types.md#post) type.

### get_post

Retrieve full information of a post. Equivalent to `Client.get_post()`.

| Name | Type | Description |
|---|---|---|
| `token` | `str` | Unique post token, or a full `divar.ir/v/<token>` URL. |

Returns the [PostFull](types.md#postfull) fields as JSON: `token`,
`title`, `url`, `categories`, `publish_date`, `city`, `district`,
`description`, `data`, `image_count`, and `images`.
Contact information is not included.

### list_places

List places, optionally filtered by a query matching Persian names or
English slugs. Based on `divar.places` (see [Methods](methods.md#places)).

| Name | Type | Description |
|---|---|---|
| `query` | `str` | Filter text, e.g. `کرج` or `karaj`. Default is empty (all places). |
| `limit` | `int` | Maximum places to return, clamped to 1–100. Default is 20. |

### list_categories

List categories, optionally filtered by a Persian title query.
Based on `divar.categories` (see [Methods](methods.md#categories)).

| Name | Type | Description |
|---|---|---|
| `query` | `str` | Filter text, e.g. `خودرو`. Default is empty (all categories). |
| `limit` | `int` | Maximum categories to return, clamped to 1–100. Default is 30. |

## Notes

- Search results are cached briefly and live calls are throttled, so an
  agent loop cannot hammer Divar.
- This is an unofficial client. Divar endpoints can change without notice.

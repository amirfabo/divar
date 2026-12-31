## Divar API

<p align="center">
    <a href="https://github.com/amirfabo/divar">
        <img src=".github/images/logo.jpg" alt="divar" width="356">
    </a>
    <br>
The <i><b>fast</b></i> and <i><b>free</b></i> means for interacting with <a href="https://divar.ir">divar.
ir</a>
</p>

### Features

+ **Ready**
+ **Easy**
+ **Fast**
+ **Type-hinted**
+ **MCP server** for AI clients (Claude, Cursor, ...)

### Installation

```bash
pip install git+https://github.com/amirfabo/divar.git
```

### Quick Start

```python
from divar import Client

client = Client("myapp")

# Get the last 100 posts from Mashhad
for post in client.get_posts(place_ids=3, limit=100):
    print(post)

# Get contact info of a post (auth needed)
client.authorize()
post = client.get_post(token="TOKEN")
contact = post.contact()
print(contact)
```

### MCP Server (AI clients)

Search Divar from Claude Desktop, Claude Code, Cursor, or any other
[Model Context Protocol](https://modelcontextprotocol.io) client.
The server runs locally over stdio and exposes public, read-only tools:
`search_posts`, `get_post`, `list_places`, and `list_categories`.
No login or contact details are exposed.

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

See [MCP documentation](https://github.com/amirfabo/divar/tree/main/docs/mcp.md)
for Claude Desktop, Cursor, and Claude Code setup.

### Documentation

Use the links below to read usage with examples:
- [Methods](https://github.com/amirfabo/divar/tree/main/docs/methods.md)
- [Types](https://github.com/amirfabo/divar/tree/main/docs/types.md)
- [MCP Server](https://github.com/amirfabo/divar/tree/main/docs/mcp.md)

### Support

Your support helps us continue the development and maintenance of this project ❤️

TON or USDT (*TON*): `UQDH6BLtvJheNdQNbrVyI3_4dbsDaoYsyiOHyYVL_ndJ3D7u`<br>USDT (*TRC20*): `TMXg6DL2y8EC9RfXRzonDYrRrviZMrVzaL`

### Contact

Telegram: [@ItsFaBo](https://t.me/ItsFaBo)
# DevTools MCP Server

A small Python [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
server for learning and testing three transports:

- **stdio** — a local process connected over stdin/stdout.
- **SSE** — an HTTP connection using Server-Sent Events. This is the older,
  deprecated HTTP transport.
- **Streamable HTTP** — the current HTTP transport, using MCP requests at one
  endpoint and optionally streaming responses.

This guide uses **Claude Desktop**, not Claude Code. Note that Claude Desktop's
local MCP server setup and its remote **custom connector** setup are different:
stdio is a local server; a custom connector needs a remotely reachable endpoint.

## What the server provides

### Tools

| Tool | Description |
|---|---|
| `explain_cron` | Explains a five-field cron expression |
| `validate_json` | Validates and formats JSON |
| `generate_uuid` | Generates UUID v4 identifiers (1–20 at a time) |

### Other MCP capabilities

- Resource: `devtools://reference`
- Prompt: `developer_assistant`

## Which transport should I use?

| Transport | How it connects | Best for | Claude Desktop path |
|---|---|---|---|
| **stdio** | Claude Desktop starts a local process and exchanges MCP messages over stdin/stdout. | A personal tool running on the same computer. No network port is needed. | Add it under **Settings → Developer → Edit Config**. This is a local MCP server, not a remote custom connector. |
| **SSE** | A client connects to an HTTP Server-Sent Events endpoint (`/sse`). | Learning or checking compatibility with older MCP integrations. | Deprecated; test locally with MCP Inspector. Prefer Streamable HTTP for a new Claude custom connector. |
| **Streamable HTTP** | A client connects to one MCP HTTP endpoint (`/mcp`); responses can be streamed. | A server hosted for access by remote clients. | Use **Settings → Connectors → Add custom connector** with a reachable HTTPS URL, if available in your Claude Desktop version/account. |

For local development, start with **stdio**. For a Claude Desktop custom
connector, use **Streamable HTTP** and host the server at a remote HTTPS
endpoint. This example server has no authentication; do not expose it publicly
until you have added suitable authentication and access controls.

## Prerequisites

- Python 3.11 or newer
- [Claude Desktop](https://claude.com/download) for the stdio and custom
  connector steps
- Node.js and `npx` for the MCP Inspector steps

## Set up the project

From the monorepo root:

```bash
cd apps/devtools-mcp
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Run the unit tests:

```bash
python -m pytest -v
```

Keep the shell in `apps/devtools-mcp` for the commands below. The editable
install makes `devtools_mcp.server` importable by the virtual-environment
interpreter.

## Test 1: Local stdio server in Claude Desktop

This is the simplest end-to-end Claude Desktop test. Claude Desktop launches
the server process itself.

1. In Claude Desktop, open **Settings → Developer → Edit Config**. This opens
   `claude_desktop_config.json`.
2. Add the `devtools` entry inside the existing top-level `mcpServers` object.
   Keep any other server entries already in the file. Replace
   `/absolute/path/to/python-monorepo` with the full path to your checkout:

   ```json
   {
     "mcpServers": {
       "devtools": {
         "command": "/absolute/path/to/python-monorepo/apps/devtools-mcp/.venv/bin/python",
         "args": ["-m", "devtools_mcp.server"],
         "cwd": "/absolute/path/to/python-monorepo/apps/devtools-mcp"
       }
     }
   }
   ```

   On macOS, the config file is usually
   `~/Library/Application Support/Claude/claude_desktop_config.json`.
   Claude Desktop's **Edit Config** button opens the right file for your
   platform.
3. Save the JSON and fully quit and reopen Claude Desktop.
4. Open a chat and ask:

   > Use the DevTools `explain_cron` MCP tool with `0 9 * * 1-5`. Tell me the
   > tool result.

5. Confirm Claude calls `explain_cron` and returns a valid result. You can also
   ask it to call `validate_json` with `{"name":"Claude"}` or `generate_uuid`
   with a quantity of `3`.
6. If the server is not available, check Claude Desktop's **Developer** page
   for server status/logs and verify that the Python path in the config exists.

## Test 2: SSE transport with MCP Inspector

SSE is deprecated and intended here for transport comparison, not as the
recommended Claude connector. Test it locally with MCP Inspector:

1. In a terminal, start the SSE server:

   ```bash
   cd apps/devtools-mcp
   source .venv/bin/activate
   python -m devtools_mcp.server --transport sse --host 127.0.0.1 --port 8001
   ```

   Leave this terminal running. The SSE endpoint is
   `http://127.0.0.1:8001/sse`.
2. In a second terminal, start Inspector pointed at that endpoint:

   ```bash
   npx -y @modelcontextprotocol/inspector \
     --server-url http://127.0.0.1:8001/sse --transport sse
   ```

3. Open the URL printed by Inspector, connect, and open its **Tools** view.
4. Select `explain_cron`, enter `0 9 * * 1-5`, and invoke it. Confirm the
   response reports `"valid": true`.
5. Stop Inspector and the server with `Ctrl+C` in their respective terminals.

Claude Desktop's remote custom connector setup is intended for a remote HTTP
endpoint. Do not treat this local SSE test as a custom connector; for a new
Claude connector, use Test 3 and Streamable HTTP.

## Test 3: Streamable HTTP and Claude Desktop custom connector

### First, test the local Streamable HTTP server

This confirms the server works before deploying it as a connector:

1. Start the server on port `8002`:

   ```bash
   cd apps/devtools-mcp
   source .venv/bin/activate
   python -m devtools_mcp.server --transport streamable-http \
     --host 127.0.0.1 --port 8002
   ```

2. In a second terminal, connect MCP Inspector:

   ```bash
   npx -y @modelcontextprotocol/inspector \
     --server-url http://127.0.0.1:8002/mcp --transport http
   ```

3. In Inspector, open **Tools**, invoke `explain_cron` with
   `0 9 * * 1-5`, and confirm `"valid": true`.
4. Stop Inspector with `Ctrl+C`. Keep the server running only if continuing
   immediately to a separately secured remote test.

### Then, register it as a Claude Desktop custom connector

Claude's connector service needs to reach the MCP endpoint. A URL such as
`http://127.0.0.1:8002/mcp` is only reachable from your own computer, so it
cannot be used as a remote connector URL. You need to deploy the server to an
HTTPS host (or use a secure development tunnel) and make sure the `/mcp` route
is reachable there.

1. Deploy the Streamable HTTP server using the hosting platform's instructions.
   Configure the process to run:

   ```bash
   python -m devtools_mcp.server --transport streamable-http \
     --host 0.0.0.0 --port 8000
   ```

   Configure the platform to route HTTPS requests to the process port. The
   server's MCP endpoint should end with `/mcp`, for example
   `https://mcp.example.com/mcp`.
2. Before making the service reachable outside your machine, add authentication
   and access controls. This sample server does not implement them.
3. In Claude Desktop, open **Settings → Connectors → Add custom connector**
   (the menu wording or availability can vary by version/account). Enter a
   connector name and the deployed HTTPS MCP URL, such as
   `https://mcp.example.com/mcp`, then complete any prompts shown.
4. Open a chat, make sure the connector is enabled for the conversation, and
   ask Claude to call `explain_cron` with `0 9 * * 1-5`.
5. Confirm Claude calls the tool and returns `"valid": true`. If connection
   fails, verify the deployed `/mcp` URL, TLS certificate, access controls, and
   server logs.

Claude Desktop's remote connector is not the same as the local stdio server
configuration. If the **Add custom connector** option is unavailable for your
account, use Test 1 for Claude Desktop or test the HTTP endpoint with Inspector.

## Run the server directly

From `apps/devtools-mcp`, with the virtual environment active:

```bash
# stdio (normally started by Claude Desktop using its config)
python -m devtools_mcp.server

# SSE
python -m devtools_mcp.server --transport sse
# http://127.0.0.1:8000/sse

# Streamable HTTP
python -m devtools_mcp.server --transport streamable-http
# http://127.0.0.1:8000/mcp
```

The two HTTP transports default to port `8000`; run only one on that port at a
time, or choose different ports using `--port`.

## Troubleshooting

- **stdio server is not listed in Claude Desktop:** confirm the JSON is valid,
  the virtual-environment Python path is absolute and exists, and restart
  Claude Desktop after saving the config.
- **Inspector cannot connect:** keep the server terminal open and check that
  the URL, port, path, and Inspector transport match.
- **Custom connector cannot reach the server:** `localhost` is not a public
  address. Use a remotely reachable HTTPS endpoint and confirm `/mcp` is routed
  to the server.
- **Port is already in use:** choose an unused port and update both the server
  command and client URL.
- **Tool call is not happening:** confirm the server/connector is enabled in
  Claude Desktop and explicitly ask it to use a named DevTools tool.

## Learning objectives

- Build an MCP server with the Python SDK.
- Expose tools, a resource, and a prompt.
- Compare stdio, legacy SSE, and Streamable HTTP.
- Test local servers with Claude Desktop and MCP Inspector.
- Understand the difference between a local MCP server and a remote connector.

## References

- [Claude Desktop local MCP setup](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
- [Claude custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)
- [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector)

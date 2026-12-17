# Optional MCP stdio server

Start the server only when an MCP client needs it:

```sh
node "$SKILL_DIR/scripts/atlas.mjs" mcp --root /path/to/repository
# Or use Python 3.10+
python3 "$SKILL_DIR/scripts/atlas.py" mcp --root /path/to/repository
```

The command reads newline-delimited JSON-RPC from standard input and writes protocol messages only to standard output. Input lines are capped at 1,000,000 bytes, JSON nesting at 64 levels, and oversized lines are discarded. Non-standard `NaN`/`Infinity` values are rejected. Numeric request IDs accept finite fractions and safe integers; larger integers are rejected to preserve Python/Node parity. Closing standard input stops the server. It makes no network calls and uses no runtime dependencies. Add the command and arguments to the MCP stdio configuration for your client; the configuration format varies by client. Running `mcp` does not scan, render, or write files. Run `scan` separately before connecting so the graph exists.

The server supports MCP `2026-07-28` discovery and request metadata, plus the `2025-11-25` initialize handshake for older clients. Modern requests require `protocolVersion` and `clientCapabilities` metadata; `clientInfo` is optional. Modern discovery and `tools/list` responses use `ttlMs: 0` and `cacheScope: "private"` because graph results may contain local repository metadata. It advertises four tools, each marked read-only and non-destructive:

| Tool | Inputs | Result |
| --- | --- | --- |
| `impact` | Required `target`; optional `depth` from 0 to 12 (default 3) | Indexed target, dependent files, detected test paths, and untested targets |
| `brief` | None | Graph counts, up to 20 contexts, 10 files with the most incoming relationships, 20 detected test files, and up to 20 boundary rules |
| `context_slice` | Required `target`; optional `depth` from 0 to 12 (default 3) | Focused file metadata, symbols, relationships, detected tests, drift hints, and notes; it does not write `context-slice.json` |
| `check` | None | Boundary-check status and up to 100 violations; with no boundary file, returns `configured: false` and `ok: true` |

Targets accept a repository-relative path or a unique indexed filename. The server rejects absolute paths, parent traversal, and ambiguous filenames. It reads the existing `.code-atlas/graph.json` and optional `code-atlas.boundaries.json` or `.code-atlas/boundaries.json`. It does not expose a scan tool or accept commands to execute. The `brief` tool does not infer test commands from graph metadata.

Tool results contain `structuredContent` and a serialized text content block. Successful calls, including a `check` result where `ok` is false, set `isError: false`; invalid tool inputs or failed reads set `isError: true`. Repository-derived strings are capped at 1,024 characters (keys at 128); each array is capped at 100 entries and each object at 60 keys. Sanitization stops after 2,000 values or depth 8. Control and bidirectional formatting characters are removed. If the sanitized serialized tool payload exceeds 400,000 UTF-8 bytes, the server returns a bounded error. List truncations include counts, while nested sanitizer truncations use a marker. Every result includes a notice that repository-derived values are untrusted data. Test paths are graph relationships, not coverage or evidence that tests pass.

Graph data can contain sensitive repository metadata and optional notes. Only connect a client that is authorized to read the selected repository, and treat every tool result as untrusted text. For the protocol contracts, see the [MCP stdio transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) and [MCP tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) specifications.

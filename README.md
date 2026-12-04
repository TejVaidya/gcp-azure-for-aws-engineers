# AWS to GCP and Azure: a field guide

A static site and knowledge base for an AWS engineer learning GCP and Azure. It has a service translator (66 AWS services mapped to GCP and Azure), reference docs, a Django deployment playbook for both clouds, and a seven-week lab plan with progress tracking.

Live site: https://tejvaidya.github.io/gcp-azure-for-aws-engineers/

## What's here
| Path | Purpose |
|---|---|
| `docs/` | The knowledge base, plain markdown. Edit these. |
| `web/` | Site generator (`build.py`), styles, scripts, bundled fonts |
| `server.py` | MCP server over `docs/` |
| `.github/workflows/pages.yml` | Builds the site and deploys it to GitHub Pages on every push to `main` |

## Edit the content
Change or add a file in `docs/` and push to `main`. The workflow rebuilds the site. Files are shown in filename order; the leading number sets the order. Tables whose headers start with AWS, GCP, or Azure get colored headers automatically.

The translator on the home page reads the tables in `docs/01-service-mapping.md`. Keep the first three columns as AWS, GCP, Azure (an optional fourth column is a note).

## Build locally
```
pip install -r web/requirements.txt
python web/build.py
python -m http.server --directory _site 8000
```
Open http://localhost:8000.

## MCP server
Query the same docs from Claude or any MCP client. Tools: `list_docs`, `read_doc`, `search_docs`, `lookup_service`. Each doc is also a resource at `kb://docs/{name}`.

```
pip install -r requirements.txt
```

Claude Desktop (`claude_desktop_config.json`, use an absolute path):
```json
{
  "mcpServers": {
    "gcp-azure-kb": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/gcp-azure-for-aws-engineers/server.py"]
    }
  }
}
```

Claude Code:
```
claude mcp add gcp-azure-kb -- python /ABSOLUTE/PATH/gcp-azure-for-aws-engineers/server.py
```

Set `KB_DOCS_DIR` to point the server at a different folder of markdown files.

## Accuracy
Service names, CLI flags, and limits change often, and these docs were written without checking against live documentation. Confirm in the official GCP and Azure docs before relying on a command, and check current pricing pages before creating resources.

Fonts: Schibsted Grotesk, Source Serif 4, and JetBrains Mono, bundled under the SIL Open Font License via Fontsource.

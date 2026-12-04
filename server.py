"""MCP server exposing the GCP/Azure-for-AWS-engineers knowledge base.

Run:  python server.py            (stdio transport, for Claude Desktop / Claude Code)
Env:  KB_DOCS_DIR  optional path to the markdown docs (default: ./docs next to this file)
"""
import os
import re
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DOCS_DIR = Path(os.environ.get("KB_DOCS_DIR", Path(__file__).parent / "docs")).resolve()
mcp = FastMCP("gcp-azure-kb")


def _docs() -> dict[str, Path]:
    return {p.name: p for p in sorted(DOCS_DIR.glob("*.md"))}


def _resolve(name: str) -> Path | None:
    docs = _docs()
    if name in docs:
        return docs[name]
    if not name.endswith(".md"):
        name += ".md"
    if name in docs:
        return docs[name]
    matches = [k for k in docs if name.lower().removesuffix(".md") in k.lower()]
    return docs[matches[0]] if len(matches) == 1 else None


@mcp.tool()
def list_docs() -> str:
    """List all knowledge-base documents with their titles."""
    out = []
    for name, path in _docs().items():
        first = path.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        out.append(f"{name}: {first}")
    return "\n".join(out) or "No docs found in " + str(DOCS_DIR)


@mcp.tool()
def read_doc(name: str) -> str:
    """Read one document in full. `name` is a filename like '01-service-mapping.md' or a unique fragment like 'mapping'."""
    path = _resolve(name)
    if path is None:
        return f"No unique doc matching '{name}'. Use list_docs."
    return path.read_text(encoding="utf-8")


@mcp.tool()
def search_docs(query: str, max_results: int = 8) -> str:
    """Keyword search across all docs. Returns the best-matching sections (heading + snippet) with file names."""
    terms = [t for t in re.findall(r"[\w\-\.]+", query.lower()) if len(t) > 1]
    if not terms:
        return "Empty query."
    hits = []
    for name, path in _docs().items():
        text = path.read_text(encoding="utf-8")
        sections = re.split(r"(?m)^(?=#{1,3} )", text)
        for sec in sections:
            low = sec.lower()
            score = sum(low.count(t) for t in terms)
            if all(t in low for t in terms):
                score += 10
            if score:
                heading = sec.strip().splitlines()[0] if sec.strip() else name
                hits.append((score, name, heading, sec.strip()[:900]))
    hits.sort(key=lambda h: -h[0])
    if not hits:
        return "No matches."
    return "\n\n---\n\n".join(
        f"[{n}] {h}\n{snip}" for _, n, h, snip in hits[:max_results]
    )


@mcp.tool()
def lookup_service(name: str) -> str:
    """Find the GCP and Azure equivalents of a service (e.g. 'Athena', 'Secrets Manager', 'Firehose') from the mapping table."""
    path = _resolve("01-service-mapping.md")
    if path is None:
        return "Mapping doc missing."
    q = name.lower().strip()
    rows, category = [], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            category = line[3:].strip()
        elif line.startswith("|") and not line.startswith("|---") and q in line.lower():
            if line.lower().startswith("| aws"):
                continue
            rows.append(f"({category}) {line}")
    return "\n".join(rows) or f"No mapping row mentions '{name}'. Try search_docs."


@mcp.resource("kb://docs/{name}")
def doc_resource(name: str) -> str:
    """A knowledge-base document as a resource."""
    return read_doc(name)


if __name__ == "__main__":
    mcp.run()

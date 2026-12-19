from pathlib import Path
from mcp.server import MCPServer

mcp = MCPServer("notes")
NOTES = Path(__file__).parent / "notes"

@mcp.tool()
def search_notes(query: str) -> list[str]:
    """Find notes whose text contains the query."""
    hits = NOTES.glob("*.md")
    return [p.name for p in hits if query.lower() in p.read_text().lower()]

@mcp.tool()
def read_note(name: str) -> str:
    """Return the full text of one note."""
    return (NOTES / Path(name).name).read_text()

mcp.run()

"""server.py with one change: read_note raises ToolError for a missing note, so the model gets a
message it can act on instead of a bare "Error executing tool"."""
from pathlib import Path
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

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
    path = NOTES / Path(name).name
    if not path.exists():
        raise ToolError(f"No note named {name}. Call search_notes first.")
    return path.read_text()

mcp.run()

import datetime, pathlib

ROOT = pathlib.Path("memory").resolve()
INDEX = ROOT / "MEMORY.md"
MAX_LINES = 200

def note(name: str) -> pathlib.Path:
    path = (ROOT / name).resolve()
    if path.parent != ROOT or path.suffix != ".md" or path == INDEX:
        raise ValueError(f"{name} isn't a valid note name")
    return path

def index_lines() -> list[str]:
    return INDEX.read_text().splitlines() if INDEX.exists() else []

def save_memory(name: str, summary: str, text: str) -> str:
    path = note(name)
    ROOT.mkdir(exist_ok=True)
    path.write_text(f"Saved {datetime.date.today()}\n{text}\n")
    entry = f"- {name}: {' '.join(summary.split())}"
    kept = [ln for ln in index_lines() if not ln.startswith(f"- {name}:")]
    INDEX.write_text("\n".join(kept + [entry]) + "\n")
    return f"Saved {name}"

def read_memory(name: str) -> str:
    return note(name).read_text()

def load_index() -> str:
    newest = index_lines()[-MAX_LINES:]
    return "\n".join(newest) or "(empty)"

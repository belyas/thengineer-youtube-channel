"""No model: what memory.py does with bad names, repeated saves and too many
notes. Works in a temporary folder."""
import os, tempfile
os.chdir(tempfile.mkdtemp())
import memory

for name in ("../config.py", "../../secrets.md", "MEMORY.md"):
    try:
        memory.save_memory(name, "oops", "oops")
    except ValueError as err:
        print("refused:", err)

memory.save_memory("tests.md", "how to run the tests", "old command")
memory.save_memory("tests.md", "how to run the tests, moved", "new command")
print("saved tests.md twice, index lines:", len(memory.index_lines()))
print("note now says:", memory.read_memory("tests.md").splitlines()[-1])

for i in range(249):
    memory.save_memory(f"note-{i}.md", f"fact {i}", "...")
loaded = memory.load_index().splitlines()
print(f"notes saved: {len(memory.index_lines())}, loaded: {len(loaded)}")
print("tests.md still in the loaded index:",
      any(line.startswith("- tests.md:") for line in loaded))

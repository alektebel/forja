"""One stub per stage. The TODO line points at the stage page, which holds the task."""
import json
import pathlib

HINTS = {}
for _row in json.loads((pathlib.Path(__file__).parent.parent / "lessons.json").read_text("utf-8")):
    HINTS.setdefault(_row["file"], {})[_row["target"]] = f"stage {_row['id']}: {_row['title']}"

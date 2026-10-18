"""Import the supplied exercise HTML as inert, offline Qt rich text.

Usage: python tools/import_bmb830_exercises.py /path/to/ExercisesWithSol.html
Scripts, styles, links, event handlers and external images are not imported.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path

DESTINATION = (
    Path(__file__).resolve().parents[1]
    / "src/computational_biomedicine_study_hub/content/bmb830/exercises"
)


class ExerciseImporter(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.sections = 0
        self.skip = 0
        self.number = ""
        self.parts: list[str] = []
        self.exercises: list[dict[str, str]] = []
        self.image_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "section":
            if self.sections:
                self.sections += 1
            else:
                match = re.fullmatch(r"exercise-(\d+\.\d+)", attributes.get("id") or "")
                if match:
                    self.number = match[1]
                    self.sections = 1
                    self.parts = []
            return
        if not self.sections:
            return
        if tag in ("script", "style", "button"):
            self.skip += 1
        if self.skip:
            return
        if tag == "img":
            source = attributes.get("src") or ""
            if source.startswith("data:image/png;base64,"):
                data = base64.b64decode(source.split(",", 1)[1], validate=True)
                if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("Invalid PNG")
                name = f"figure-{self.image_count:03d}.png"
                (DESTINATION / name).write_bytes(data)
                self.image_count += 1
                self.parts.append(f'<p><img src="{name}" width="600"></p>')
            return
        if tag in {
            "p",
            "pre",
            "code",
            "h2",
            "h3",
            "h4",
            "ul",
            "ol",
            "li",
            "table",
            "tr",
            "td",
            "th",
            "strong",
            "em",
            "br",
        }:
            self.parts.append(f"<{tag}>")

    def handle_endtag(self, tag: str) -> None:
        if tag == "section" and self.sections:
            self.sections -= 1
            if not self.sections:
                self.exercises.append({"number": self.number, "html": "".join(self.parts)})
            return
        if not self.sections:
            return
        if tag in ("script", "style", "button"):
            self.skip -= 1
            return
        if not self.skip and tag in {
            "p",
            "pre",
            "code",
            "h2",
            "h3",
            "h4",
            "ul",
            "ol",
            "li",
            "table",
            "tr",
            "td",
            "th",
            "strong",
            "em",
        }:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self.sections and not self.skip:
            self.parts.append(escape(data))


def main() -> None:
    raw = Path(sys.argv[1]).read_bytes()
    DESTINATION.mkdir(parents=True, exist_ok=True)
    parser = ExerciseImporter()
    parser.feed(raw.decode("utf-8"))
    expected = [
        f"{chapter}.{exercise}"
        for chapter, count in enumerate((9, 9, 8, 7, 5, 4, 5), 1)
        for exercise in range(1, count + 1)
    ]
    if [item["number"] for item in parser.exercises] != expected:
        raise ValueError("Unexpected exercise catalogue; inspect source before importing")
    payload = {
        "source": "ExercisesWithSol.html",
        "author": "Veit Schwämmle",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "note": "Source questions, code, recorded output, explanations and PNG figures; not executed by this import. External datasets and R packages are not bundled.",
        "exercises": parser.exercises,
    }
    (DESTINATION / "catalogue.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Imported {len(parser.exercises)} exercises and {parser.image_count} figures")


if __name__ == "__main__":
    main()

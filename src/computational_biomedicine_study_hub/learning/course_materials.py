"""Discover one course's local study files from names alone."""

from __future__ import annotations

import os
import re
import stat
import unicodedata
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path(r"D:\MSC_COMPUTATIONAL_BIOMEDICINE\CURSOS")
COURSE_FOLDERS = {
    "DM857": "intro progr",
    "DM847": "BIOINF",
    "BMB830": "Biostatistics R I",
    "BMB831": "Biostatistics R II",
}
_SKIP = {
    "__pycache__",
    "software",
    "licenses",
    "node_modules",
    "renv",
    "venv",
    "site-packages",
    "build",
    "dist",
    "vendor",
    "target",
    "raw_data",
}
_FORMATS = {
    ".pdf",
    ".docx",
    ".pptx",
    ".md",
    ".htm",
    ".html",
    ".py",
    ".ipynb",
    ".r",
    ".rmd",
    ".qmd",
}
_MAX_ENTRIES = 50_000
_MAX_ITEMS = 2_000

# Test the file name first, then its nearest folders. Never infer completion
# or assessment scores from the presence of a file.
_TOPICS = {
    "oral": r"\boral\b|whiteboard|examen|eksamen|\bexam\b",
    "oop": r"\b(oo|oop)\b|(?<!exercise )(?<!lab )class(es)?\b|dataclass|overriding|decorator",
    "algorithms": r"recurs|sort|permutation|anagram|timing|find|algorit",
    "alignment": r"alignment|alineamiento|blast|motif|motivo|tfbs",
    "networks": r"network|netværk|redes|gorilla|enrichment|gwas|popgen",
    "models": r"hmm|m[ao]rkov|machine ?learning|pca|cluster|fcm|regress|multivaria|fuzzy",
    "transcriptomics": r"rna ?seq|transcript|scanpy|single ?cell",
    "proteomics": r"proteom|protein",
    "metabolomics": r"metabolom|lc ms|\bbat\b",
    "statistics": r"statistic|estadistic|probab|distribution|testing|t test|p value",
    "data": r"visuali[sz]|visual ?method|manipula|csv|hdf5|arrays?|data frame|data ?manage",
    "omics": r"omics|omica",
    "project": r"proje[ck]t|proyect|sandpile|phase|fase",
    "exercises": r"exerci|ejercicio|øvelse|\blab\b",
}
_SOLUTION = re.compile(
    r"solution|with ?sol\b|answer|solucion|respuesta|corregid|løsning|facit|\bsol\b"
)


def search_text(text: str) -> str:
    """Make names such as 'RNA_seq', 'RNA-seq' and accented topics searchable."""
    plain = unicodedata.normalize("NFKD", text.casefold())
    return re.sub(r"[\W_]+", " ", "".join(c for c in plain if not unicodedata.combining(c))).strip()


@dataclass(frozen=True, slots=True)
class Material:
    path: Path
    topic: str
    solution: bool


@dataclass(frozen=True, slots=True)
class CourseIndex:
    folder: Path
    items: tuple[Material, ...] = ()
    available: bool = True
    partial: bool = False


def _classify(relative: Path, course_code: str) -> Material:
    names = [search_text(s) for s in reversed(relative.with_suffix("").parts)]
    topic = next(
        (
            key
            for name in names
            for key, pattern in _TOPICS.items()
            if (course_code == "DM857" or key not in {"oop", "algorithms"})
            and re.search(pattern, name)
        ),
        "general",
    )
    return Material(relative, topic, any(_SOLUTION.search(name) for name in names))


def _linked(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _local_folder(path: Path) -> bool:
    """Check each ancestor without following symlinks or Windows junctions."""
    if not path.is_absolute() or path.drive.startswith("\\\\") or ".." in path.parts:
        return False
    try:
        for part in (*reversed(path.parents), path):
            info = part.lstat()
            if _linked(info) or not stat.S_ISDIR(info.st_mode):
                return False
    except (OSError, ValueError):
        return False
    return True


def material_path(folder: Path, material: Material) -> Path | None:
    """Revalidate before revealing a containing folder."""
    relative = material.path
    if relative.anchor or ".." in relative.parts or relative.suffix.lower() not in _FORMATS:
        return None
    path = folder / relative
    if not _local_folder(path.parent):
        return None
    try:
        info = path.lstat()
    except (OSError, ValueError):
        return None
    return path if stat.S_ISREG(info.st_mode) and not _linked(info) else None


def index_course(root: Path, course_code: str) -> CourseIndex:
    """Scan only the selected subject, with bounded work and explicit partial results."""
    folder = root / COURSE_FOLDERS[course_code]
    if not _local_folder(folder):
        folder_by_code = root / course_code
        if not _local_folder(folder_by_code):
            return CourseIndex(folder, available=False)
        folder = folder_by_code
    pending = [folder]
    items: list[Material] = []
    visited = 0
    partial = False
    while pending:
        current = pending.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    visited += 1
                    if visited > _MAX_ENTRIES or len(items) >= _MAX_ITEMS:
                        partial = True
                        pending.clear()
                        break
                    if entry.name.startswith((".", "~", "__")) or entry.name.casefold() in _SKIP:
                        continue
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except OSError:
                        partial = True
                        continue
                    if _linked(info):
                        continue
                    path = Path(entry.path)
                    if stat.S_ISDIR(info.st_mode):
                        pending.append(path)
                    elif stat.S_ISREG(info.st_mode) and path.suffix.lower() in _FORMATS:
                        items.append(_classify(path.relative_to(folder), course_code))
        except OSError:
            if current == folder:
                return CourseIndex(folder, available=False)
            partial = True
    items.sort(key=lambda m: (m.solution, m.path.name.casefold(), str(m.path).casefold()))
    return CourseIndex(folder, tuple(items), partial=partial)

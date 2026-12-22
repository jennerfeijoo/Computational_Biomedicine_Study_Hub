"""Exercise the local file browser without touching learner files or preferences."""

from __future__ import annotations

from pathlib import Path
from threading import get_ident

import pytest
from PySide6.QtCore import QSettings, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFileDialog
from pytestqt.qtbot import QtBot

from computational_biomedicine_study_hub.content.course_material_profiles import (
    COURSE_MATERIAL_PROFILES,
)
from computational_biomedicine_study_hub.i18n import AppLocale, Translator
from computational_biomedicine_study_hub.learning import course_materials as materials
from computational_biomedicine_study_hub.ui.pages import course_materials_dialog as browser


def _file(folder: Path, name: str) -> Path:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("raise RuntimeError('No course content may be executed')", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("code", "filename", "topic"),
    [
        ("DM857", "Lecture/Python_Classes.docx", "oop"),
        ("DM847", "Exercise_2_Sequence_Alignment.pdf", "alignment"),
        ("BMB830", "V_Basic_Statistics_class_notes.Rmd", "statistics"),
        ("BMB831", "2711/Advanced_RNAseq.R", "transcriptomics"),
    ],
)
def test_index_is_scoped_to_one_course_and_ignores_auxiliary_files(
    tmp_path: Path, code: str, filename: str, topic: str
) -> None:
    folder = tmp_path / materials.COURSE_FOLDERS[code]
    path = _file(folder, filename)
    for name in (
        "software/X.py",
        ".git/data.pdf",
        "renv/abc.r",
        "__pycache__/x.py",
        "~$backup.docx",
        "untrusted.pdf.exe",
    ):
        _file(folder, name)
    _file(tmp_path, "OTHER/study.pdf")
    index = materials.index_course(tmp_path, code)
    assert index.available and not index.partial
    assert index.folder == folder
    assert index.items == (materials.Material(Path(filename), topic, False),)
    assert materials.material_path(folder, index.items[0]) == path


def test_index_limits_and_traversal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert not materials.index_course(tmp_path, "DM847").available
    folder = tmp_path / "DM847"
    for name in ("Exercise.pdf", "Lesson.md"):
        _file(folder, name)
    outside = _file(tmp_path, "Other.pdf")
    monkeypatch.setattr(materials, "_MAX_ITEMS", 1)
    index = materials.index_course(tmp_path, "DM847")
    assert index.folder == folder and index.partial and len(index.items) == 1
    for wrong in (outside, Path("../Other.pdf"), Path("test.cmd")):
        assert materials.material_path(folder, materials.Material(wrong, "general", False)) is None


def test_does_not_follow_links_or_swapped_paths(tmp_path: Path) -> None:
    folder = tmp_path / "BMB831"
    item = _file(folder, "class.R")
    outside = _file(tmp_path, "OTHER/secret.R")
    original = materials.index_course(tmp_path, "BMB831").items[0]
    item.rename(folder / "class.bak")
    try:
        item.symlink_to(outside)
        (folder / "linked").symlink_to(outside.parent, target_is_directory=True)
    except OSError:
        pytest.skip("This system does not allow symbolic links")
    assert materials.index_course(tmp_path, "BMB831").items == ()
    assert materials.material_path(folder, original) is None
    assert (
        materials.material_path(
            folder, materials.Material(Path("linked/secret.R"), "general", False)
        )
        is None
    )


@pytest.mark.parametrize("locale", tuple(AppLocale))
def test_filter_and_open_only_a_folder(
    tmp_path: Path, locale: AppLocale, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _file(tmp_path, "DM847/Semana_1/Análisis_RNA-seq.R")
    _file(tmp_path, "DM847/Soluciones/Análisis_RNAseq.ipynb")
    _file(tmp_path, "DM847/ExercisesWithSol.pdf")
    _file(tmp_path, "DM847/Análisis_Alignment.pdf")
    settings = QSettings(str(tmp_path / "test.ini"), QSettings.Format.IniFormat)
    settings.setValue("materials/root", str(tmp_path))
    opened: list[QUrl] = []

    def open_folder(url: QUrl) -> bool:
        opened.append(url)
        return True

    monkeypatch.setattr(QDesktopServices, "openUrl", open_folder)
    dialog = browser.CourseMaterialsDialog("DM847", Translator(locale), settings=settings)
    qtbot.addWidget(dialog)
    dialog.show()
    qtbot.waitUntil(dialog._refresh.isEnabled)
    assert dialog._status.text() == "2 / 4"
    assert not dialog._solutions.isChecked()
    dialog._query.setText("analisis rna_seq")
    assert dialog._status.text() == "1 / 4"
    dialog._solutions.setChecked(True)
    assert dialog._status.text() == "2 / 4"
    dialog._topic.setCurrentIndex(dialog._topic.findData("alignment"))
    assert not dialog._reveal.isEnabled()
    dialog._topic.setCurrentIndex(0)
    dialog._query.setText("semana")
    assert dialog._status.text() == "1 / 4"
    dialog._reveal.click()
    assert len(opened) == 1 and opened[0].isLocalFile()
    assert Path(opened[0].toLocalFile()) == path.parent
    path.rename(path.with_suffix(".old"))
    dialog._reveal.click()
    assert len(opened) == 1 and dialog._status.text() != "1 / 4"
    dialog._refresh.click()
    qtbot.waitUntil(dialog._refresh.isEnabled)
    assert not dialog._reveal.isEnabled()
    assert settings.allKeys() == ["materials/root"]


def test_picker_saves_only_valid_root_and_uses_worker(
    tmp_path: Path, qtbot: QtBot, monkeypatch: pytest.MonkeyPatch
) -> None:
    _file(tmp_path, "CURSOS/intro progr/Exercise_Set_1.pdf")
    settings = QSettings(str(tmp_path / "test.ini"), QSettings.Format.IniFormat)
    settings.setValue("materials/root", str(tmp_path / "missing"))
    threads = []

    def scan(root: Path, course_code: str) -> materials.CourseIndex:
        threads.append(get_ident())
        return materials.index_course(root, course_code)

    monkeypatch.setattr(browser, "index_course", scan)
    selected = iter([str(tmp_path / "unavailable"), str(tmp_path / "CURSOS")])
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args: next(selected))
    dialog = browser.CourseMaterialsDialog("DM857", Translator(), settings=settings)
    qtbot.addWidget(dialog)
    qtbot.waitUntil(dialog._refresh.isEnabled)
    assert not dialog._reveal.isEnabled() and "intro progr" in dialog._status.text()
    dialog._choose.click()
    qtbot.waitUntil(dialog._refresh.isEnabled)
    assert settings.value("materials/root") == str(tmp_path / "missing")
    dialog._choose.click()
    qtbot.waitUntil(dialog._refresh.isEnabled)
    assert settings.value("materials/root") == str(tmp_path / "CURSOS")
    assert dialog._status.text() == "1 / 1"
    assert len(threads) == 3 and get_ident() not in threads


def test_course_labels_and_topics_are_available_in_every_language() -> None:
    assert set(COURSE_MATERIAL_PROFILES) == set(materials.COURSE_FOLDERS)
    assert set(browser._PRACTICE) == set(materials.COURSE_FOLDERS)
    assert set(browser._TOPICS) == {*materials._TOPICS, "general"}
    for names in (*browser._TOPICS.values(), *browser._PRACTICE.values()):
        assert len(names) == len(AppLocale) and all(names)
    for profile in COURSE_MATERIAL_PROFILES.values():
        assert all(profile.assessment_focus.for_locale(locale).strip() for locale in AppLocale)

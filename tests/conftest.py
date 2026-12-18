"""Never read or write a learner's native Qt settings from the test suite."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings, QStandardPaths


@pytest.fixture(autouse=True)
def isolated_qt_profile(tmp_path: Path) -> Iterator[None]:
    previous_format = QSettings.defaultFormat()
    QStandardPaths.setTestModeEnabled(True)
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(tmp_path))
    yield
    QSettings.setDefaultFormat(previous_format)
    QStandardPaths.setTestModeEnabled(False)

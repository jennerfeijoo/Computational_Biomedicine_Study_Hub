"""Exercise the actual tutor installed by the desktop window."""

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QLabel

from computational_biomedicine_study_hub.ui.widgets import FloatingTutorChat


def test_floating_tutor_resize_limits_are_reasonable(qtbot):
    panel = FloatingTutorChat(settings=QSettings(), context_provider=lambda: "Example")
    qtbot.addWidget(panel)
    assert panel.minimumWidth() < panel.maximumWidth()
    assert panel.minimumHeight() < panel.maximumHeight()
    panel.resize(540, 570)
    panel.toggle_minimized()
    assert panel.height() == 54
    panel.toggle_minimized()
    assert panel.height() == 570


def test_floating_tutor_hides_context_label(qtbot):
    panel = FloatingTutorChat(settings=QSettings(), context_provider=lambda: "Example")
    qtbot.addWidget(panel)
    panel.show_panel()
    assert panel.findChild(QLabel, "floatingTutorContext").isHidden()

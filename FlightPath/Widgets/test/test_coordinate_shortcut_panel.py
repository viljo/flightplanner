import re
import pytest
from FlightPath.Widgets.CoordinateShortcutPanel import CoordinateShortcutPanel
from FlightPath.Widgets.Dialogs.CoordinateShortcutsDialog import CoordinateShortcut
from qgis.PyQt.QtTest import QSignalSpy
from qgis.PyQt.QtWidgets import QLayout
from qgis.core import QgsPointXY, Qgis


@pytest.fixture
def default_shortcuts() -> list[CoordinateShortcut]:
    return [
        CoordinateShortcut("Point A", QgsPointXY(10, 20), "EPSG:4326"),
        CoordinateShortcut("Point B", QgsPointXY(30, 40), "EPSG:4326"),
        CoordinateShortcut("Point C", QgsPointXY(50, 60), "EPSG:4326")
    ]


@pytest.fixture
def empty_panel(qapp):
    return CoordinateShortcutPanel()


@pytest.fixture
def panel_with_shortcuts(empty_panel, default_shortcuts):
    empty_panel.set_shortcuts(shortcuts=default_shortcuts)
    return empty_panel


def get_shortcut_names(panel: CoordinateShortcutPanel) -> list[str]:
    return [panel.shortcut_selector.itemText(i) for i in range(panel.shortcut_selector.count())]


def select_shortcut(panel: CoordinateShortcutPanel, index: int):
    panel.shortcut_selector.setCurrentIndex(index)


def test_coordinate_shortcut_panel_is_empty(empty_panel):
    assert empty_panel.windowTitle() == "Coordinate Shortcuts"
    assert empty_panel.shortcuts == []
    assert empty_panel.minimumWidth() == 200


def test_coordinate_shortcut_panel_with_args_inserts_shortcuts(qapp, default_shortcuts):
    panel = CoordinateShortcutPanel(default_shortcuts)
    assert panel.shortcuts == default_shortcuts
    assert panel.name_input.text() == default_shortcuts[0].name
    assert panel.panel_buttons.save_button.text() == "Update"


def test_set_shortcuts(panel_with_shortcuts: CoordinateShortcutPanel):
    new_shortcuts = [CoordinateShortcut(
        "Point A", QgsPointXY(10, 20), "EPSG:4326")]
    panel_with_shortcuts.set_shortcuts(new_shortcuts)
    assert panel_with_shortcuts.shortcuts == new_shortcuts
    assert get_shortcut_names(panel_with_shortcuts) == [
        sc.name for sc in new_shortcuts]


def test_clear_shortcuts(panel_with_shortcuts: CoordinateShortcutPanel):
    select_shortcut(panel_with_shortcuts, 1)
    assert panel_with_shortcuts.get_shortcut(
    ) == panel_with_shortcuts.shortcuts[1]

    panel_with_shortcuts.clear()

    assert panel_with_shortcuts.name_input.text() == ""
    assert panel_with_shortcuts.coordinate_input_x.text() == ""
    assert panel_with_shortcuts.coordinate_input_y.text() == ""


def test_shortcut_selected_signal(panel_with_shortcuts: CoordinateShortcutPanel, default_shortcuts: list[CoordinateShortcut]):

    shortcutSpy = QSignalSpy(panel_with_shortcuts.shortcutSelectionChanged)
    shortcut = default_shortcuts[1]
    assert len(shortcutSpy) == 0
    select_shortcut(panel_with_shortcuts, 1)
    assert panel_with_shortcuts.get_shortcut() == shortcut
    assert len(shortcutSpy) == 1
    # Extract the QgsPoint from the signal
    emitted_point = shortcutSpy[0][0]
    assert emitted_point == shortcut.point


def test_shortcuts_changed_signal_emitted_when_inputs_are_valid_and_save_clicked(panel_with_shortcuts: CoordinateShortcutPanel, default_shortcuts: list[CoordinateShortcut]):

    changeSpy = QSignalSpy(panel_with_shortcuts.shortcutsChanged)
    panel_with_shortcuts.clear()
    assert len(changeSpy) == 0
    new_shortcut = CoordinateShortcut(
        "Point D",
        QgsPointXY(70, 80),
        "EPSG:4326"
    )
    panel_with_shortcuts.set_inputs(
        new_shortcut
    )
    panel_with_shortcuts.panel_buttons.save_button.click()
    assert len(changeSpy) == 1
    emitted_shortcuts = changeSpy[0][0]
    assert emitted_shortcuts[-1] == new_shortcut

    assert emitted_shortcuts == panel_with_shortcuts.shortcuts
    assert get_shortcut_names(panel_with_shortcuts) == [
        sc.name for sc in emitted_shortcuts]


def test_shortcut_input_failed_signal_emitted_when_empty_fields(empty_panel: CoordinateShortcutPanel):
    errorSpy = QSignalSpy(empty_panel.shortcut_input_failed)
    assert len(errorSpy) == 0

    # Test empty inputs
    empty_panel.clear()
    empty_panel.panel_buttons.save_button.click()
    assert len(errorSpy) == 1
    assert errorSpy[0][0] == Qgis.MessageLevel.Warning
    assert errorSpy[0][1] == CoordinateShortcutPanel.INPUT_ERROR_EMPTY_XY


def test_shortcut_input_failed_signal_emitted_when_invalid_coordinate(empty_panel: CoordinateShortcutPanel):
    errorSpy = QSignalSpy(empty_panel.shortcut_input_failed)

    # Test invalid coordinate inputs
    empty_panel.set_inputs(
        CoordinateShortcut("Test", QgsPointXY(0, 0), "EPSG:4326")
    )
    empty_panel.coordinate_input_x.setText("invalid")
    empty_panel.panel_buttons.save_button.click()
    assert len(errorSpy) == 1
    assert errorSpy[0][0] == Qgis.MessageLevel.Warning
    assert errorSpy[0][1] == CoordinateShortcutPanel.INPUT_ERROR_INVALID_XY


def test_shortcut_input_failed_signal_emitted_when_empty_name(empty_panel: CoordinateShortcutPanel):
    errorSpy = QSignalSpy(empty_panel.shortcut_input_failed)

    # Test missing name input
    empty_panel.name_input.setText("")
    empty_panel.coordinate_input_x.setText("10")
    empty_panel.coordinate_input_y.setText("20")
    empty_panel.panel_buttons.save_button.click()
    assert len(errorSpy) == 1
    assert errorSpy[0][0] == Qgis.MessageLevel.Warning
    assert errorSpy[0][1] == CoordinateShortcutPanel.INPUT_ERROR_EMPTY_NAME


def test_select_invalid_index_does_not_emit_signal(panel_with_shortcuts: CoordinateShortcutPanel):
    shortcutSpy = QSignalSpy(panel_with_shortcuts.shortcutSelectionChanged)
    assert len(shortcutSpy) == 0
    select_shortcut(panel_with_shortcuts, -1)  # Invalid index
    assert len(shortcutSpy) == 0
    select_shortcut(
        panel_with_shortcuts,
        panel_with_shortcuts.shortcut_selector.count()  # Invalid index
    )
    assert len(shortcutSpy) == 0


def test_shortcut_name_is_modified_when_a_shurtcut_is_selected_and_save_is_clicked(panel_with_shortcuts: CoordinateShortcutPanel):
    changeSpy = QSignalSpy(panel_with_shortcuts.shortcutsChanged)
    assert len(changeSpy) == 0
    new_shortcut = CoordinateShortcut(
        "Point D",
        QgsPointXY(70, 80),
        "EPSG:4326"
    )
    panel_with_shortcuts.set_inputs(
        new_shortcut
    )
    panel_with_shortcuts.panel_buttons.save_button.click()
    assert len(changeSpy) == 1
    emitted_shortcuts = changeSpy[0][0]
    # first index automatically is selected
    assert emitted_shortcuts[0] == new_shortcut

    assert emitted_shortcuts == panel_with_shortcuts.shortcuts
    assert get_shortcut_names(panel_with_shortcuts) == [
        sc.name for sc in emitted_shortcuts]

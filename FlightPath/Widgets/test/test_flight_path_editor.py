import pytest
import numpy as np
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsPoint
from FlightPath.Widgets.FlightPathEditor import FlightPathEditor
from FlightPath.FlightPath import FlightPath
from Units.Position import Position

from Units.Velocity import Velocity


@pytest.fixture
def default_flight_path_editor(qapp):
    return FlightPathEditor(QgsPoint(0, 0))


@pytest.fixture
def default_flight_path():
    return FlightPath(Position.from_qgis_point(QgsPoint(100, 0)).to_ndarray(), Velocity(100, Velocity.Unit.KPH))


def test_setPoint_sets_point(default_flight_path_editor: FlightPathEditor):
    default_flight_path_editor.set_point(QgsPoint(100, 0))
    assert default_flight_path_editor.position_input.position() == QgsPoint(100, 0, 0)


def test_add_path_adds_path(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    assert default_flight_path_editor.velocity_input.velocity(
    ) == default_flight_path.initial_velocity
    # rotation is True North, but qgis uses angle fromm x-axis
    assert default_flight_path_editor.heading.text() == "0.00"
    assert default_flight_path_editor.position_input.x_input.text() == "100.00000"
    assert default_flight_path_editor.position_input.y_input.text() == "0.00000"
    assert default_flight_path_editor.position_input.z_input.text() == "0.00000"


def test_clear_resets_widget_state(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.clear()
    assert default_flight_path_editor.velocity_input.is_zero()
    assert default_flight_path_editor.heading.text() == "0"
    assert default_flight_path_editor.position_input.x_input.text() == "0.00000"
    assert default_flight_path_editor.position_input.y_input.text() == "0.00000"
    assert default_flight_path_editor.position_input.z_input.text() == "0.00000"


def test_path_changed_is_only_emitted_when_a_new_path_is_saved(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    path_changed_spy = QSignalSpy(default_flight_path_editor.path_changed)
    default_flight_path_editor.related_widget.panel_buttons.apply_button.click()
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 1

    default_flight_path_editor.set_point(QgsPoint(200, 0))
    default_flight_path_editor.related_widget.panel_buttons.apply_button.click()
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 2

    emitted_path: FlightPath = path_changed_spy[1][0]
    assert np.allclose(emitted_path.R, default_flight_path.R)
    assert np.allclose(
        emitted_path.initial_position,
        np.array([[200], [0], [0]])
    )
    assert emitted_path.initial_velocity == default_flight_path.initial_velocity
    assert len(emitted_path) == len(default_flight_path)

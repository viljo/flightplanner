import pytest
import numpy as np
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsPoint
from FlightPath.Widgets.FlightPathEditor import FlightPathEditor, RelationWidget
from FlightPath.FlightPath import FlightPath, FlightRelation
from Units.Position import Position
from Units.Distance import Distance
from Units.Velocity import Velocity
from FlightPath.Widgets.Components.CourseDifferenceInput import CourseDifference, AngleType


@pytest.fixture
def default_flight_path_editor(qapp):
    return FlightPathEditor(QgsPoint(0, 0))


@pytest.fixture
def default_flight_path():
    return FlightPath(Position.from_qgis_point(QgsPoint(100, 0)).to_ndarray(), Velocity(100, Velocity.Unit.KPH))

@pytest.fixture
def default_relation_widget(qapp):
    return RelationWidget()

@pytest.fixture
def default_flight_relation():
    return FlightRelation(
        0,
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
            FlightRelation.Type.BY_DISTANCE: Distance(10, Distance.Unit.METERS),
            FlightRelation.Type.BY_TIME: 10,
            FlightRelation.Type.BY_SIDE_ANGLE: np.radians(45),
            FlightRelation.Type.BY_COURSE_DIFFERENCE: CourseDifference(35, AngleType.ASPECT_ANGLE)
        }
    )

def test_setPoint_sets_point(default_flight_path_editor: FlightPathEditor):
    default_flight_path_editor.set_point(QgsPoint(100, 0))
    assert default_flight_path_editor.position_input.position() == QgsPoint(100, 0, 0)


def test_add_path_adds_path(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    assert default_flight_path_editor.velocity_input.velocity(
    ) == default_flight_path.initial_velocity
    # rotation is True North, but qgis uses angle fromm x-axis
    assert default_flight_path_editor.course.text() == "0.00"
    assert default_flight_path_editor.position_input.x_input.text() == "100.00000"
    assert default_flight_path_editor.position_input.y_input.text() == "0.00000"
    assert default_flight_path_editor.position_input.z_input.text() == "0.00000"


def test_clear_resets_widget_state(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.clear()
    assert default_flight_path_editor.velocity_input.is_zero()
    assert default_flight_path_editor.course.text() == "0"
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


def test_flight_widget_emits_relation_input_failed(default_relation_widget: RelationWidget, default_flight_relation: FlightRelation):
    # Default relation does nothing
    default_relation_widget.set_relation(default_flight_relation)
    #default_flight_path_editor.related_widget.panel_buttons.apply_button.click()
    path_input_failed_spy = QSignalSpy(default_relation_widget.relation_input_failed)
    assert len(path_input_failed_spy) == 0

    # Set distance to erroruous value (delta height > distance)
    default_relation_widget.delta_height_input.set_distance(Distance(100, Distance.Unit.METERS))
    default_relation_widget.panel_buttons.apply_button.click()
    assert len(path_input_failed_spy) == 1
    
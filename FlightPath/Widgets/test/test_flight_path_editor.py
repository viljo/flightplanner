import pytest
import numpy as np
from qgis.PyQt.QtTest import QSignalSpy
from qgis.core import QgsPoint, Qgis
from FlightPath.Widgets.FlightPathEditor import FlightPathEditor, RelationWidget,  LayerID
from FlightPath.FlightPath import FlightPath, FlightRelation
from Units.Position import Position
from Units.Distance import Distance
from Units.Velocity import Velocity
from FlightPath.Widgets.Components.CourseDifferenceInput import CourseDifference, AngleType
from unittest.mock import MagicMock
from qgis.PyQt.QtCore import Qt  # Add this import for Qt
from FlightPath.FlightRelationManager import FlightRelationManager


@pytest.fixture
def default_flight_path_editor(qapp) -> FlightPathEditor:
    return FlightPathEditor(QgsPoint(0, 0))


@pytest.fixture
def default_flight_path() -> FlightPath:
    return FlightPath(Position.from_qgis_point(QgsPoint(100, 0)).to_ndarray(), Velocity(100, Velocity.Unit.KPH))


@pytest.fixture
def another_flight_path() -> FlightPath:
    return FlightPath(Position.from_qgis_point(QgsPoint(200, 0)).to_ndarray(), Velocity(150, Velocity.Unit.KPH))


@pytest.fixture
def default_relation_widget(qapp) -> RelationWidget:
    return RelationWidget()


@pytest.fixture
def default_flight_relation() -> FlightRelation:
    return FlightRelation(
        "",
        {
            FlightRelation.Type.BY_SPEED: Velocity(10),
            FlightRelation.Type.BY_DISTANCE: Distance(10, Distance.Unit.M),
            FlightRelation.Type.BY_TIME: 10,
            FlightRelation.Type.BY_SIDE_ANGLE: np.radians(45),
            FlightRelation.Type.BY_COURSE_DIFFERENCE: CourseDifference(
                35, AngleType.ASPECT_ANGLE)
        }
    )


@pytest.fixture
def default_flight_path_editor_with_relation_widget(qapp, default_flight_relation: FlightRelation) -> FlightPathEditor:
    path = FlightPathEditor(QgsPoint(0, 0))
    path.related_widget.set_relation(default_flight_relation)

    # Set a layer so that the relation widget becomes visible
    path.set_availiable_layer_names([
        LayerID("layer1", "Layer 1")
    ])
    path.related_layer_input.setCurrentIndex(1)  # Change to 'Layer 1'

    return path


def widget_to_float(lineEdit) -> float:
    if lineEdit.text() == "":
        return 0.0
    else:
        return float(lineEdit.text().replace(",", "."))


def test_setPoint_sets_point(default_flight_path_editor: FlightPathEditor):
    default_flight_path_editor.set_point(QgsPoint(100, 0))
    assert default_flight_path_editor.position_input.position() == QgsPoint(100, 0, 0)


def test_set_path_adds_path(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    assert default_flight_path_editor.current_path is default_flight_path
    assert default_flight_path_editor.relation is None  # No relation set
    assert default_flight_path_editor.parent_layer_name is None  # No relation set

    assert default_flight_path_editor.velocity_input.velocity(
    ) == default_flight_path.initial_velocity
    # rotation is True North, but qgis uses angle fromm x-axis
    assert default_flight_path_editor.course.text() == "0.00"
    assert default_flight_path_editor.position_input.position() == QgsPoint(100, 0, 0)

    assert default_flight_path_editor.position_input.current_widget() is default_flight_path_editor.position_input._xyz_widget

    assert default_flight_path_editor.position_input.current_widget().position() == QgsPoint(100, 0, 0)
    assert float(default_flight_path_editor.position_input._xyz_widget._x_input.text()) == 100.0
    assert float(default_flight_path_editor.position_input._xyz_widget._y_input.text()) == 0.0
    assert float(default_flight_path_editor.position_input._xyz_widget._z_input.text()) == 0.0

    assert float(default_flight_path_editor.position_input._lat_long_alt_widget._long_input.text()) == 0.0
    assert float(default_flight_path_editor.position_input._lat_long_alt_widget._lat_input.text()) == 0.0
    assert float(default_flight_path_editor.position_input._lat_long_alt_widget._alt_input.text()) == 0.0


def test_clear_resets_widget_state(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.clear()
    assert default_flight_path_editor.velocity_input.is_zero()
    assert default_flight_path_editor.course.text() == "0"
    assert default_flight_path_editor.position_input.position() == QgsPoint(0, 0, 0)
    assert default_flight_path_editor.related_layer_input.currentText() == "None"
    assert default_flight_path_editor.position_input.current_widget().position() == QgsPoint(0, 0, 0)


def test_path_changed_is_only_emitted_when_a_new_path_is_saved(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    path_changed_spy = QSignalSpy(default_flight_path_editor.path_changed)

    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 0

    # Nothing happens if the same path is saved
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 0

    default_flight_path_editor.set_point(QgsPoint(200, 0))
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 1

    emitted_path: FlightPath = path_changed_spy[0][0]
    assert np.allclose(emitted_path.R, default_flight_path.R)
    assert np.allclose(
        emitted_path.initial_position,
        np.array([[200], [0], [0]])
    )
    assert emitted_path.initial_velocity == default_flight_path.initial_velocity
    assert len(emitted_path) == len(default_flight_path)


def test_flight_path_editor_currentIndexChanged_signal(default_flight_path_editor: FlightPathEditor):
    visibility_spy = QSignalSpy(default_flight_path_editor.related_layer_input.currentIndexChanged)  # nopep8
    assert len(visibility_spy) == 0
    default_flight_path_editor.set_availiable_layer_names(
        [
            LayerID("layer1", "Layer 1")
        ]
    )

    assert len(visibility_spy) == 2
    default_flight_path_editor.related_layer_input.setCurrentIndex(
        1)  # Change to 'Layer 1'
    assert len(
        visibility_spy) == 3, "Visibility update logic should be triggered after selecting a layer"
    default_flight_path_editor.related_layer_input.setCurrentIndex(
        0)  # Change to 'None'
    assert len(visibility_spy) == 4


def test_clicking_save_updates_fields(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    path_changed_spy = QSignalSpy(default_flight_path_editor.path_changed)

    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.set_point(QgsPoint(200, 0))
    default_flight_path_editor.panel_buttons.save_button.click()
    assert len(path_changed_spy) == 1

    expected_path = FlightPath(Position.from_qgis_point(
        QgsPoint(200, 0)).to_ndarray(), Velocity(100, Velocity.Unit.KPH))
    assert path_changed_spy[0][0] == expected_path


def test_set_path_sets_internal_variables(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    assert default_flight_path_editor.current_path is default_flight_path
    assert default_flight_path_editor.relation is None  # No relation set
    assert default_flight_path_editor.parent_layer_name is None  # No relation set


def test_clear_resets_internal_variables(default_flight_path_editor: FlightPathEditor, default_flight_path: FlightPath):
    default_flight_path_editor.set_path(default_flight_path)
    default_flight_path_editor.clear()

    assert default_flight_path_editor.current_path is None
    assert default_flight_path_editor.relation is None
    assert default_flight_path_editor.parent_layer_name is ""


# ########################## RelationWidget testing ###############################


def test_relation_widget_visibility_logic(default_flight_path_editor: FlightPathEditor):
    # Mock the setVisible method
    default_flight_path_editor.related_widget.setVisible = MagicMock()

    default_flight_path_editor.set_availiable_layer_names([
        LayerID("none", "None"),
        LayerID("layer1", "Layer 1")
    ])

    # Simulate selecting a layer with a relation in the dropdown menu
    default_flight_path_editor.related_layer_input.setCurrentIndex(1)  # Change to 'Layer 1'

    # Verify that setVisible was called with True
    default_flight_path_editor.related_widget.setVisible.assert_called_with(
        True)

    # Simulate changing the dropdown to 'None'
    default_flight_path_editor.related_layer_input.setCurrentIndex(0)  # Change to 'None'

    # Verify that setVisible was called with False
    default_flight_path_editor.related_widget.setVisible.assert_called_with(
        False)


def test_relation_widget_visibility_disables_path_editor_fields(default_flight_path_editor: FlightPathEditor):
    default_flight_path_editor.set_enabled = MagicMock()

    default_flight_path_editor.set_availiable_layer_names(
        [
            LayerID("none", "None"),
            LayerID("layer1", "Layer 1")
        ]
    )
    default_flight_path_editor.set_enabled.assert_called_with(True)

    # Simulate selecting a layer with a relation in the dropdown menu
    default_flight_path_editor.related_layer_input.setCurrentIndex(
        1)  # Change to 'Layer 1'
    default_flight_path_editor.set_enabled.assert_called_with(False)

    # Simulate changing the dropdown to 'None'
    default_flight_path_editor.related_layer_input.setCurrentIndex(
        0)  # Change to 'None'
    default_flight_path_editor.set_enabled.assert_called_with(True)


def test_relation_widget_initialization(default_relation_widget: RelationWidget):
    assert default_relation_widget.velocity_input.velocity() == 0
    assert default_relation_widget.course_difference_input.get_course_difference() == CourseDifference(0, AngleType.COURSE_DIFFERENCE)  # nopep8
    assert default_relation_widget.inclination_input.text() == ""
    assert default_relation_widget.side_angle_input.text() == "90"
    assert default_relation_widget.distance_input.get_distance().as_meters() == 0
    assert default_relation_widget.delta_height_input.get_distance().as_meters() == 0
    assert default_relation_widget.time_input.text() == "0"


def test_clear_resets_inputs(default_relation_widget: RelationWidget):
    default_relation_widget.side_angle_input.setText("45")
    assert default_relation_widget.side_angle_input.text() == "45"
    default_relation_widget.clear()
    assert default_relation_widget.side_angle_input.text() == "0"
    assert default_relation_widget.inclination_input.text() == "0"


def test_set_relation_updates_inputs(default_relation_widget: RelationWidget, default_flight_relation: FlightRelation):
    default_relation_widget.set_relation(default_flight_relation)
    assert default_relation_widget.velocity_input.velocity() == default_flight_relation.velocity()  # nopep8
    assert default_relation_widget.distance_input.get_distance() == default_flight_relation.distance()  # nopep8
    assert default_relation_widget.delta_height_input.get_distance() == default_flight_relation.delta_height()  # nopep8


def test_relation_widget_get_relation(default_relation_widget: RelationWidget, default_flight_relation: FlightRelation):
    default_relation_widget.set_relation(default_flight_relation)
    relation = default_relation_widget.get_relation()

    assert relation == FlightRelation(
        "",
        {
            FlightRelation.Type.BY_SPEED: default_relation_widget.velocity_input.velocity(),
            FlightRelation.Type.BY_DISTANCE: default_relation_widget.distance_input.get_distance(),
            FlightRelation.Type.BY_DELTA_HEIGHT: default_relation_widget.delta_height_input.get_distance(),
            FlightRelation.Type.BY_SIDE_ANGLE: widget_to_float(
                default_relation_widget.side_angle_input),
            FlightRelation.Type.BY_COURSE_DIFFERENCE: default_relation_widget.course_difference_input.get_course_difference()
        }
    )


def test_relation_widget_set_relation_does_not_emit_path_changed(default_flight_path_editor: FlightPathEditor, default_flight_relation: FlightRelation):
    default_flight_path_editor.related_widget.set_relation(default_flight_relation)

    path_changed_spy = QSignalSpy(default_flight_path_editor.path_changed)

    assert len(path_changed_spy) == 0, "path_changed signal was emitted"

    # Only save button triggers path_changed
    default_flight_path_editor.panel_buttons.save_button.click()

    assert len(path_changed_spy) == 1, "path_changed signal was not emitted"


def test_flight_path_relatedPathChanged_is_emited(default_flight_path_editor_with_relation_widget: FlightPathEditor, default_flight_relation: FlightRelation):
    # Todo
    relation_changed_spy = QSignalSpy(default_flight_path_editor_with_relation_widget.relatedPathChanged)  # nopep8

    assert len(relation_changed_spy) == 0, "relatedPathChanged was emitted before save what clicked"  # nopep8

    # Only save button triggers path_changed
    default_flight_path_editor_with_relation_widget.panel_buttons.save_button.click()

    assert len(relation_changed_spy) == 1, "path_changed signal was not emitted"
    relation: FlightRelation = relation_changed_spy[0][0]
    assert relation_changed_spy[0][1] == "Layer 1"
    assert relation == default_flight_relation


def test_flight_path_relatedPathChanged_is_emited_only_when_relation_is_changed(default_flight_path_editor_with_relation_widget: FlightPathEditor):
    # Todo
    relation_changed_spy = QSignalSpy(
        default_flight_path_editor_with_relation_widget.relatedPathChanged)

    # Repeated saving without changes does not emit signal
    for i in range(0, 5):
        # Only save button triggers path_changed
        default_flight_path_editor_with_relation_widget.panel_buttons.save_button.click()

    assert len(relation_changed_spy) == 1, "path_changed signal was not emitted"
    assert relation_changed_spy[0][0] == default_flight_path_editor_with_relation_widget.relation
    assert relation_changed_spy[0][1] == "Layer 1"

    assert default_flight_path_editor_with_relation_widget.relation == relation_changed_spy[
        0][0]
    assert default_flight_path_editor_with_relation_widget.parent_layer_name == "Layer 1"


def test_flight_path_relatedPathChanged_is_emited_with_remove_id(default_flight_path_editor_with_relation_widget: FlightPathEditor, default_flight_relation: FlightRelation):
    # Todo
    relation_changed_spy = QSignalSpy(
        default_flight_path_editor_with_relation_widget.relatedPathChanged)
    default_flight_path_editor_with_relation_widget.related_widget.set_relation(
        default_flight_relation)

    default_flight_path_editor_with_relation_widget.related_layer_input.setCurrentIndex(1)  # nopep8

    default_flight_path_editor_with_relation_widget.panel_buttons.save_button.click()
    assert len(relation_changed_spy) == 1, "path_changed signal was not emitted"

    assert default_flight_path_editor_with_relation_widget.relation == relation_changed_spy[
        0][0]
    first_emited_relation = relation_changed_spy[0][0]
    assert first_emited_relation.id != FlightRelationManager.NO_RELATION

    # Simulate choosing layer "None"
    default_flight_path_editor_with_relation_widget.related_layer_input.setCurrentIndex(0)  # nopep8

    default_flight_path_editor_with_relation_widget.panel_buttons.save_button.click()
    assert len(relation_changed_spy) == 2, "path_changed signal was not emitted"

    second_emited_relation = relation_changed_spy[1][0]
    assert second_emited_relation.id == FlightRelationManager.NO_RELATION

    assert first_emited_relation != second_emited_relation
    assert first_emited_relation.id != second_emited_relation.id

    assert relation_changed_spy[0][1] != default_flight_path_editor_with_relation_widget.parent_layer_name
    assert relation_changed_spy[0][1] == relation_changed_spy[1][1], "Parent layer name was not changed"
    assert relation_changed_spy[1][1] == "Layer 1"

    # Internal state variables have been reset
    assert default_flight_path_editor_with_relation_widget.relation == None
    assert default_flight_path_editor_with_relation_widget.parent_layer_name == ""


def test_faulty_flight_relation_raises_error(default_relation_widget: RelationWidget):
    default_relation_widget.side_angle_input.setText("0")
    default_relation_widget.distance_input.set_distance(
        Distance(50, Distance.Unit.M))
    default_relation_widget.delta_height_input.set_distance(
        Distance(100, Distance.Unit.M))

    try:
        _ = default_relation_widget.get_relation()
    except (ValueError) as e:
        assert str(
            e) == "Height difference cannot be larger than the total distance"


def test_user_interaction_updates_both_widgets(default_flight_path_editor: FlightPathEditor):
    # Simulate user setting path
    default_flight_path_editor.set_point(QgsPoint(200, 0))
    default_flight_path_editor.velocity_input.set_input(
        Velocity(150, Velocity.Unit.KPH))

    # Simulate user setting relation
    relation_widget = default_flight_path_editor.related_widget
    relation_widget.distance_input.set_distance(Distance(100, Distance.Unit.M))
    relation_widget.delta_height_input.set_distance(
        Distance(50, Distance.Unit.M))

    # Verify updates
    assert default_flight_path_editor.velocity_input.velocity(
    ).as_kilometers_per_hour() == 150
    assert relation_widget.distance_input.get_distance().as_meters() == 100
    assert relation_widget.delta_height_input.get_distance().as_meters() == 50

    default_flight_path_editor.panel_buttons.save_button.click()

    # Fields remain the same after save
    assert default_flight_path_editor.velocity_input.velocity(
    ).as_kilometers_per_hour() == 150
    assert relation_widget.distance_input.get_distance().as_meters() == 100
    assert relation_widget.delta_height_input.get_distance().as_meters() == 50


def test_flight_path_widget_emits_relation_input_failed(default_flight_path_editor: FlightPathEditor):
    default_flight_path_editor.related_widget.distance_input.set_distance(
        Distance(50, Distance.Unit.M))
    default_flight_path_editor.related_widget.delta_height_input.set_distance(
        Distance(100, Distance.Unit.M))  # Faulty delta height

    default_flight_path_editor.set_availiable_layer_names([
        LayerID("none", "None"),
        LayerID("layer1", "Layer 1")
    ])
    default_flight_path_editor.related_layer_input.setCurrentIndex(
        1)  # Change to 'Layer 1'

    relation_input_failed_spy = QSignalSpy(
        default_flight_path_editor.relation_input_failed)
    assert len(
        relation_input_failed_spy) == 0, "relation_input_failed signal was emited before pressing save"

    default_flight_path_editor.panel_buttons.save_button.click()

    assert len(
        relation_input_failed_spy) == 1, "relation_input_failed signal was not emitted"
    [level, message] = relation_input_failed_spy[0]
    assert level == Qgis.MessageLevel.Warning, f"Expected level: {Qgis.MessageLevel.Warning}, but got: {level}"
    assert "Height difference cannot be larger than the total distance" in message, "Unexpected error message"

"""
This module contains the FlightPathEditor, which is a dock widget that allows the user to edit a FlightPath object.
The FlightPathEditor inherits from QgsDockWidget and provides a graphical interface for editing a FlightPath object.
The FlightPathEditor provides methods for editing the FlightPath object, including adding and removing FlightEvents,
and editing the FlightPath properties.
"""
from dataclasses import dataclass
import numpy as np
from FlightPath.Widgets.Components.CRSAwareCoordinateInput import CRSAwareCoordinateInput
from FlightPath.Widgets.Components.DistanceInput import DistanceInput
from FlightPath.TrackSymbolizer import TrackType
from Units.Position import Position
from Units import Rotation
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtGui import (QIntValidator, QDoubleValidator
                             )

from qgis.PyQt.QtWidgets import (QWidget,
                                 QDockWidget,
                                 QFormLayout,
                                 QLineEdit,
                                 QComboBox,
                                 )

from qgis.gui import QgsDockWidget
from qgis.core import Qgis, QgsPoint
from FlightPath import FlightPath
from FlightPath.Widgets.Components.PanelButtons import PanelButtons
from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from FlightPath.Widgets.Components.PositionInput import PositionInput
from FlightPath.Widgets.Components.CourseDifferenceInput import CourseDifferenceInput
from FlightPath.FlightRelation import FlightRelation
from FlightPath.FlightRelationManager import FlightRelationManager


@dataclass(frozen=True)
class LayerID():
    """A class to represent a layer ID."""
    layer_id: str
    layer_name: str


class RelationWidget(QWidget):
    """A widget for editing a FlightRelation."""

    def __init__(self, parent=None):
        """
        Initialize the RelationWidget.
        """
        super().__init__(parent)
        self.layout = QFormLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(5)
        self.setLayout(self.layout)

        self.velocity_input = VelocityInput(0)
        self.layout.addRow("Velocity", self.velocity_input)

        self.course_difference_input = CourseDifferenceInput()
        self.layout.addRow(self.course_difference_input)

        self.inclination_input = QLineEdit()
        self.inclination_input.setValidator(QIntValidator(-180, 180))
        self.inclination_input.setEnabled(False)
        self.layout.addRow("Inclination [deg]", self.inclination_input)

        self.side_angle_input = QLineEdit()
        self.side_angle_input.setValidator(QIntValidator(-180, 180))
        self.layout.addRow("Side Angle [deg]", self.side_angle_input)
        self.side_angle_input.setText("90")

        self.distance_input = DistanceInput(QDoubleValidator())
        self.layout.addRow("Distance", self.distance_input)

        self.delta_height_input = DistanceInput(QIntValidator(-10000, 10000))
        self.layout.addRow("Delta Height", self.delta_height_input)

        self.time_input = QLineEdit()
        self.time_input.setValidator(QIntValidator())
        self.time_input.setText("0")
        self.time_input.setEnabled(False)
        self.layout.addRow("Time [s]", self.time_input)

    def get_relation(self) -> FlightRelation:
        """ Generates a FlightRelation from the fields in RelationWidget.

            Returns:
                relation (FlightRelation): Flight relation from RelationWidget input fields
            Raises:
                ValueError|AssertionError: If a FlightRelation could not be made.

        """
        def widget_to_float(lineEdit) -> float:
            if lineEdit.text() == "":
                return 0.0
            else:
                return float(lineEdit.text().replace(",", "."))

        try:
            relation = FlightRelation(
                "",
                {
                    FlightRelation.Type.BY_SPEED: self.velocity_input.velocity(),
                    FlightRelation.Type.BY_DISTANCE: self.distance_input.get_distance(),
                    FlightRelation.Type.BY_DELTA_HEIGHT: self.delta_height_input.get_distance(),
                    FlightRelation.Type.BY_SIDE_ANGLE: widget_to_float(
                        self.side_angle_input),
                    FlightRelation.Type.BY_COURSE_DIFFERENCE: self.course_difference_input.get_course_difference()
                }
            )
        except (AssertionError, ValueError) as e:
            raise e

        return relation

    def clear(self):
        """Clear the widget."""
        self.velocity_input.clear()
        self.course_difference_input.clear()
        self.inclination_input.setText("0")
        self.distance_input.clear()
        self.time_input.setText("0")
        self.side_angle_input.setText("0")

    def set_relation(self, relation: FlightRelation | None):
        """
        Set the inputs of the widget.
        """
        if relation is None:
            return
        self.velocity_input.set_input(relation.velocity())
        self.course_difference_input.set_input(
            relation.course_difference(), relation.side_angle())    # type: ignore
        self.inclination_input.setText(
            f"{np.degrees(relation.inclination()):.2f}")
        self.distance_input.set_distance(relation.distance())
        self.time_input.setText(f"{relation.time()}")
        self.side_angle_input.setText(f"{relation.side_angle():.2f}")
        self.delta_height_input.set_distance(relation.delta_height())


class FlightPathEditor(QgsDockWidget):
    """A widget for adding the first flight path to the flight manager."""

    path_changed = pyqtSignal(FlightPath)
    path_input_failed = pyqtSignal(int, str)  # int is Qgis.MessageLevel
    relation_input_failed = pyqtSignal(int, str)  # int is Qgis.MessageLevel
    relatedPathChanged = pyqtSignal(FlightRelation, str)
    relatedPathRemove = pyqtSignal(FlightRelation)

    def __init__(self, point: QgsPoint, parent=None):
        """
        Initialize the FirstPathWidget.

        Args:
            point (QgsPoint): The starting point of the flight path.
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.setWindowTitle("Flight Path Editor")
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setFeatures(QDockWidget.DockWidgetMovable)
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        layout = QFormLayout()
        self.main_widget.setLayout(layout)

        self.velocity_input = VelocityInput()
        layout.addRow("Velocity", self.velocity_input)

        self.course = QLineEdit()
        self.course.setText("0")
        self.course.setValidator(QIntValidator(0, 360))
        layout.addRow("Course [deg]", self.course)

        self.position_input = CRSAwareCoordinateInput(point)
        layout.addRow("Position", self.position_input)

        self.track_type = QComboBox()
        self.track_type.addItems([str(t) for t in TrackType])
        layout.addRow("Track type", self.track_type)

        self.panel_buttons = PanelButtons()
        self.panel_buttons.accepted.connect(self.__add_path)
        self.panel_buttons.cancelled.connect(self.__cancel_path)

        self.related_layer_input = QComboBox()
        self.related_layer_input.addItem("None")
        self.related_layer_input.currentIndexChanged.connect(
            self.__onCurrentIndexChanged)
        layout.addRow("Related Layer", self.related_layer_input)

        self.related_widget = RelationWidget()
        self.related_widget.hide()

        layout.addWidget(self.related_widget)
        layout.addWidget(self.panel_buttons)

        self.current_path: FlightPath = None
        self.relation: FlightRelation = None
        self.parent_layer_name = ""

    def __add_path(self):
        """Add the flight path to the flight manager."""
        velocity = self.velocity_input.velocity()
        pos = self.position_input.position()
        velocity.altitude = pos.z()
        point = Position.from_qgis_point(pos).to_ndarray()
        course = np.radians(float(self.course.text()))

        try:
            new_path = FlightPath(
                initial_position=point,
                initial_velocity=velocity,
                course=course,
                inclination=0,
                path_type=TrackType(self.track_type.currentText())
            )
        except (AssertionError, ValueError) as e:
            self.path_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return

        new_relation = self._get_new_relation()
        relation_changed = (new_relation and self.relation != new_relation)
        relation_removed = (not new_relation and self.relation)
        path_changed = (self.current_path != new_path)

        if relation_changed:
            self.parent_layer_name = self.related_layer_input.currentText()
            self.relatedPathChanged.emit(new_relation, self.parent_layer_name)
            self.relation = new_relation

        elif relation_removed:
            self.relatedPathChanged.emit(self.relation, self.parent_layer_name)
            self.relation = None
            self.parent_layer_name = ""

        if relation_changed or relation_removed or path_changed:
            self.path_changed.emit(new_path)
            self.current_path = new_path

        self.panel_buttons.set_update_text()
        # TrackType is always disabled after first run
        self.track_type.setEnabled(False)

    def _get_new_relation(self):
        """Retrieve the new relation from the related widget if visible."""
        try:
            relation = self.related_widget.get_relation()
        except (AssertionError, ValueError) as e:
            self.relation_input_failed.emit(
                Qgis.MessageLevel.Warning, str(e))
            return None

        if not self.related_widget.isHidden():
            return relation
        elif self.relation:
            self.relation = relation
            self.relation.id = FlightRelationManager.NO_RELATION  # Mark for removal
        return None

    def set_availiable_layer_names(self, layerIDs: list[LayerID]):
        layerIDs.insert(0, LayerID("None", "None"))
        self.related_layer_input.clear()
        self.related_layer_input.addItems(
            [name.layer_name for name in layerIDs])

    def set_point(self, point: QgsPoint):
        """Set the starting point of the flight path."""
        self.position_input.set_data(np.array([point.x(), point.y(), point.z()]))  # nopep8

    def set_path(self, path: FlightPath, relation: FlightRelation | None = None, related_layer_name: str | None = None):
        """Set the flight path to edit."""
        rotation: float = Rotation.rotation_to_azimuth_degrees(path.R)

        self.velocity_input.set_input(path.initial_velocity)
        self.velocity_input.setEnabled(relation is None)

        self.course.setText(f"{rotation:.2f}")
        self.course.setEnabled(relation is None)

        self.set_point(Position.from_ndarray(path.initial_position).to_qgis_point())  # nopep8
        self.related_widget.set_relation(relation)
        self.course.setEnabled(relation is None)
        self.position_input.set_enabled(relation is None)
        self.related_widget.setVisible(relation is not None)
        if relation is not None and related_layer_name is not None:
            index = self.related_layer_input.findText(related_layer_name)
            if index != -1:
                self.related_layer_input.setCurrentIndex(index)

        # Load variables
        self.relation = relation
        self.parent_layer_name = related_layer_name
        self.current_path = path

        self.track_type.setCurrentText(path.ptype)
        self.related_widget.set_relation(relation)
        self.related_widget.setVisible(relation is not None)
        self.panel_buttons.set_update_text()

    def set_crs(self, crs):
        """Set the coordinate reference system."""
        self.position_input.set_crs(crs)

    def __cancel_path(self):
        """Cancel adding the flight path."""
        self.clear(True)

    def set_enabled(self, enabled: bool):
        """Enable or disable the widget."""
        self.velocity_input.setEnabled(enabled)
        self.position_input.set_enabled(enabled)
        self.course.setEnabled(enabled)

    def clear(self, clear_track_type=False):
        """Reset widget to its default state."""
        self.panel_buttons.clear()
        self.position_input.clear()
        self.related_layer_input.setCurrentIndex(0)
        self.course.setText("0")
        self.track_type.setEnabled(clear_track_type)
        self.track_type.setCurrentIndex(0)
        self.set_enabled(True)

        # Reset internal variables
        self.current_path: FlightPath = None
        self.relation: FlightRelation = None
        self.parent_layer_name = ""

    def __onCurrentIndexChanged(self, index: int):
        """Update the related layer input when the current text changes."""
        is_related = index != 0
        self.related_widget.setVisible(is_related)
        self.set_enabled(not is_related)
        self.related_widget.clear()

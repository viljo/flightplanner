"""
This module contains the FlightPathEditor, which is a dock widget that allows the user to edit a FlightPath object.
The FlightPathEditor inherits from QgsDockWidget and provides a graphical interface for editing a FlightPath object.
The FlightPathEditor provides methods for editing the FlightPath object, including adding and removing FlightEvents,
and editing the FlightPath properties.
"""
from dataclasses import dataclass
import numpy as np
from FlightPath.Widgets.Components.DistanceInput import DistanceInput
from FlightPath.curve_calculations import rotationMatrix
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
                                 QComboBox
                                 )

from qgis.gui import QgsDockWidget
from qgis.core import Qgis, QgsPoint
from FlightPath import FlightPath
from FlightPath.Widgets.Components.PanelButtons import PanelButtons
from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from FlightPath.Widgets.Components.PositionInput import PositionInput
from FlightPath.FlightRelation import FlightRelation


@dataclass(frozen=True)
class LayerID():
    """A class to represent a layer ID."""
    layer_id: str
    layer_name: str


class RelationWidget(QWidget):
    applied = pyqtSignal(FlightRelation)
    """A widget for editing a FlightRelation."""

    def __init__(self, parent=None):
        """
        Initialize the RelationWidget.
        """
        super().__init__(parent)
        self.layout = QFormLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.setLayout(self.layout)

        self.veloctiy_input = VelocityInput(0)
        self.layout.addRow("Velocity", self.veloctiy_input)

        self.course_difference_input = QLineEdit()
        self.course_difference_input.setValidator(QIntValidator(0, 360))
        self.layout.addRow(
            "Course Difference [deg]", self.course_difference_input)

        self.inclination_input = QLineEdit()
        self.inclination_input.setValidator(QIntValidator(-180, 180))
        self.inclination_input.setEnabled(False)
        self.layout.addRow("Inclination [deg]", self.inclination_input)

        self.aspect_angle_input = QLineEdit()
        self.aspect_angle_input.setValidator(QIntValidator(-180, 180))
        self.layout.addRow("Aspect Angle [deg]", self.aspect_angle_input)
        self.aspect_angle_input.setText("90")

        self.distance_input = DistanceInput(QDoubleValidator())
        self.layout.addRow("Distance", self.distance_input)

        self.delta_height_input = DistanceInput(QIntValidator(-10000, 10000))
        self.delta_height_input.set_enabled(False)
        self.layout.addRow("Delta Height", self.delta_height_input)

        self.time_input = QLineEdit()
        self.time_input.setValidator(QIntValidator())
        self.time_input.setText("0")
        self.time_input.setEnabled(False)
        self.layout.addRow("Time [s]", self.time_input)

        self.panel_buttons = PanelButtons(
            PanelButtons.Buttons.APPLY | PanelButtons.Buttons.CANCEL)
        # self.panel_buttons.cancelled.connect(self.on_cancel)
        self.panel_buttons.applied.connect(self.__onApplied)
        # self.panel_buttons.removed.connect(self.on_remove)
        self.layout.addWidget(self.panel_buttons)

    def __onApplied(self):
        """
        Emit the accepted signal.
        """
        def widget_to_float(lineEdit) -> float:
            if lineEdit.text() == "":
                return 0.0
            else:
                return float(lineEdit.text().replace(",", "."))

        inclination = widget_to_float(self.inclination_input)
        course = widget_to_float(self.course_difference_input)

        R = rotationMatrix(
            np.radians(course),
            np.radians(inclination),
        )
        self.applied.emit(
            FlightRelation(
                "",
                {
                    # FlightRelation.Type.BY_SPEED: self.veloctiy_input.velocity(),
                    FlightRelation.Type.BY_ROTATION: R,
                    FlightRelation.Type.BY_DISTANCE: self.distance_input.get_distance(),
                    FlightRelation.Type.BY_DELTA_HEIGHT: self.delta_height_input.get_distance(),
                    # FlightRelation.Type.BY_TIME: widget_to_int(self.time_input),
                    FlightRelation.Type.BY_ASPECT_ANGLE: widget_to_float(
                        self.aspect_angle_input),
                    FlightRelation.Type.BY_SIDE_ANGLE: False,
                    FlightRelation.Type.BY_COURSE_DIFFERENCE: True,
                }
            )
        )

    def clear(self):
        """Clear the widget."""
        self.veloctiy_input.clear()
        self.course_difference_input.setText("0")
        self.inclination_input.setText("0")
        self.distance_input.clear()
        self.time_input.setText("0")
        self.aspect_angle_input.setText("90")

    def set_relation(self, relation: FlightRelation | None):
        """
        Set the inputs of the widget.
        """
        if relation is None:
            self.clear()
            return
        self.veloctiy_input.set_input(relation.velocity())
        course_difference = relation.course_difference()
        if course_difference < 0:
            course_difference += 360
        self.course_difference_input.setText(
            f"{course_difference:.2f}")
        self.inclination_input.setText(
            f"{np.degrees(relation.inclination()):.2f}")
        self.distance_input.set_distance(relation.distance())
        self.time_input.setText(f"{relation.time()}")
        self.aspect_angle_input.setText(f"{relation.aspect_angle():.2f}")
        self.delta_height_input.set_distance(relation.delta_height())

        print(f"{relation.aspect_angle()=}, \
              {relation.velocity()=}, \
              {relation.distance()=}, \
              {relation.course_difference()=}, \
              {relation.delta_height()=}, \
              {relation.inclination()=}")


class FlightPathEditor(QgsDockWidget):
    """A widget for adding the first flight path to the flight manager."""

    path_changed = pyqtSignal(FlightPath)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)
    relatedPathChanged = pyqtSignal(FlightRelation)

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

        self.position_input = PositionInput(point)

        self.velocity_input = VelocityInput()

        layout.addRow("Velocity", self.velocity_input)

        self.heading = QLineEdit()
        self.heading.setText("0")
        self.heading.setValidator(QIntValidator(0, 360))
        layout.addRow("Heading [deg]", self.heading)

        layout.addRow(self.position_input)

        self.track_type = QComboBox()
        self.track_type.addItems([str(t) for t in TrackType])
        layout.addRow("Track type", self.track_type)

        self.panel_buttons = PanelButtons()
        self.panel_buttons.accepted.connect(self.__add_path)
        self.panel_buttons.cancelled.connect(self.__cancel_path)

        self.related_layer_input = QComboBox()
        self.related_layer_input.addItem("None")
        self.related_layer_input.currentTextChanged.connect(
            self.__onCurrentTextChanged)
        layout.addRow("Related Layer", self.related_layer_input)

        self.related_widget = RelationWidget()
        self.related_widget.hide()
        self.related_widget.applied.connect(self.__onApplied)

        layout.addWidget(self.related_widget)
        layout.addWidget(self.panel_buttons)

        self.current_path: FlightPath = None

        # keep track of the last applied relation
        self.relation: FlightRelation = None

    def __onApplied(self, relation: FlightRelation):
        self.relation = relation

    def set_availiable_layer_names(self, layerIDs: list[LayerID]):
        layerIDs.insert(0, LayerID("None", "None"))
        self.related_layer_input.clear()
        self.related_layer_input.addItems(
            [name.layer_name for name in layerIDs])
        self.related_layer_input.setEnabled(len(layerIDs) > 1)

    def set_point(self, point: QgsPoint):
        """Set the starting point of the flight path.

        Args:
            point (QgsPoint): The starting point of the flight path.
        """
        self.position_input.set_position(point)

    def set_path(self, path: FlightPath, relation: FlightRelation | None = None, related_layer_name: str | None = None):
        """Set the flight path to edit.
        Args:
            path (FlightPath): The flight path to edit.
        """
        self.current_path = path
        rotation: float = Rotation.rotation_to_degrees(path.R)
        if rotation < 0:
            rotation += 360

        self.velocity_input.set_input(path.initial_velocity)
        self.velocity_input.setEnabled(relation is None)

        self.heading.setText(f"{rotation-90:.2f}")
        self.heading.setEnabled(relation is None)

        self.set_point(Position.from_ndarray(
            path.initial_position).to_qgis_point())
        self.position_input.set_enabled(relation is None)
        if relation is not None and related_layer_name is not None:
            index = self.related_layer_input.findText(related_layer_name)
            if index != -1:
                self.related_layer_input.setCurrentIndex(index)
        self.track_type.setCurrentText(path.ptype)
        self.related_widget.set_relation(relation)
        self.related_widget.setVisible(relation is not None)

    def __add_path(self):
        """Add the flight path to the flight manager."""
        velocity = self.velocity_input.velocity()
        point = Position.from_qgis_point(
            self.position_input.position()).to_ndarray()
        heading = np.radians(float(self.heading.text()))
        new_path = None
        try:
            new_path = FlightPath(
                initial_position=point,
                initial_velocity=velocity,
                heading=heading,
                inclination=0,
                path_type=TrackType(self.track_type.currentText())
            )
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return

        if self.current_path != new_path:
            self.path_changed.emit(
                new_path
            )
            self.current_path = new_path
        self.panel_buttons.set_update_text()

        if self.relation is not None:
            self.relation.id = self.related_layer_input.currentText()
            self.relatedPathChanged.emit(
                self.relation)
            self.relation = None

        self.track_type.setEnabled(False)

    def __cancel_path(self):
        """Cancel adding the flight path."""
        self.clear(True)

    def clear(self, clear_track_type=False):
        """Reset widget to its default state."""
        self.panel_buttons.clear()
        self.position_input.clear()
        self.related_layer_input.setCurrentIndex(0)
        self.heading.setText("0")
        self.track_type.setEnabled(clear_track_type)
        self.track_type.setCurrentIndex(0)

    def __onCurrentTextChanged(self, text: str):
        """Update the related layer input when the current text changes."""
        self.related_widget.setVisible(text != "None")
        self.related_widget.clear()

"""
This module contains the FlightPathEditor, which is a dock widget that allows the user to edit a FlightPath object.
The FlightPathEditor inherits from QgsDockWidget and provides a graphical interface for editing a FlightPath object.
The FlightPathEditor provides methods for editing the FlightPath object, including adding and removing FlightEvents,
and editing the FlightPath properties.
"""
import numpy as np
from FlightPath.TrackSymbolizer import TrackType
from Units.Position import Position
from Units import Rotation
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtGui import (QIntValidator,
                             QDoubleValidator
                             )

from qgis.PyQt.QtWidgets import (QWidget,
                                 QDockWidget,
                                 QVBoxLayout,
                                 QFormLayout,
                                 QLineEdit,
                                 QComboBox
                                 )

from qgis.gui import QgsDockWidget
from qgis.core import Qgis, QgsPoint
from ..FlightPath import FlightPath
from .Components.PanelButtons import PanelButtons
from .Components.VelocityInput import VelocityInput


class FlightPathEditor(QgsDockWidget):
    """A widget for adding the first flight path to the flight manager."""

    path_changed = pyqtSignal(FlightPath)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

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
        self.top_layout = QVBoxLayout()
        layout = QFormLayout()
        self.main_widget.setLayout(self.top_layout)

        self.x_input = QLineEdit()
        self.x_input.setText(f"{point.x():5.5f}")
        self.x_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.y_input = QLineEdit()
        self.y_input.setText(f"{point.y():5.5f}")
        self.y_input.setValidator(QDoubleValidator(0, 10000, 5))

        self.z_input = QLineEdit()
        self.z_input.setValidator(QDoubleValidator(0, 10000, 5))
        if point.is3D():
            self.z_input.setText(f"{point.z():5.5f}")
        else:
            self.z_input.setText("0,0")

        self.velocity_input = VelocityInput()

        layout.addRow("Velocity", self.velocity_input)

        self.heading = QLineEdit()
        self.heading.setText("0")
        self.heading.setValidator(QIntValidator(0, 360))
        layout.addRow("Heading [deg]", self.heading)

        layout.addRow("X", self.x_input)
        layout.addRow("Y", self.y_input)
        layout.addRow("Z", self.z_input)

        self.track_type = QComboBox()
        self.track_type.addItems([str(t) for t in TrackType])
        layout.addRow("Track type", self.track_type)

        self.panel_buttons = PanelButtons()
        self.panel_buttons.accepted.connect(self.__add_path)
        self.panel_buttons.cancelled.connect(self.__cancel_path)

        self.top_layout.addLayout(layout)
        self.top_layout.addWidget(self.panel_buttons)

    def setPoint(self, point: QgsPoint):
        """Set the starting point of the flight path.

        Args:
            point (QgsPoint): The starting point of the flight path.
        """
        self.x_input.setText(f"{point.x():5.5f}")
        self.y_input.setText(f"{point.y():5.5f}")
        if point.is3D():
            self.z_input.setText(f"{point.z():5.5f}")
        else:
            self.z_input.setText(f"{0.0:5.5f}")

    def set_path(self, path: FlightPath):
        """Set the flight path to edit.
        Args:
            path (FlightPath): The flight path to edit.
        """
        self.velocity_input.set_input(path.initial_velocity)
        rotation: float = Rotation.rotation_to_degrees(path.R)
        self.heading.setText(f"{int(rotation)-90}")
        self.setPoint(Position.from_ndarray(
            path.initial_position).to_qgis_point())
        self.track_type.setCurrentText(path.ptype)

    def __add_path(self):
        """Add the flight path to the flight manager."""
        velocity = self.velocity_input.velocity()
        x = float(self.x_input.text().replace(",", "."))
        y = float(self.y_input.text().replace(",", "."))
        z = float(self.z_input.text().replace(",", "."))
        heading = np.radians(int(self.heading.text()))

        point = np.array([[x], [y], [z]])
        try:
            self.path_changed.emit(
                FlightPath(
                    initial_position=point,
                    initial_velocity=velocity,
                    heading=heading,
                    inclination=0,
                    path_type=TrackType(self.track_type.currentText())
                )
            )
            self.panel_buttons.set_update_text()
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))

        self.track_type.setEnabled(False)

    def __cancel_path(self):
        """Cancel adding the flight path."""
        self.clear(True)

    def clear(self, clear_track_type=False):
        """Reset widget to its default state."""
        self.panel_buttons.clear()
        self.x_input.clear()
        self.y_input.clear()
        self.z_input.clear()
        self.heading.setText("0")
        self.track_type.setEnabled(clear_track_type)
        self.track_type.setCurrentIndex(0)


from qgis.PyQt.QtWidgets import (QFormLayout,
                                 QHBoxLayout,
                                 QLabel,
                                 QLineEdit,
                                 QWidget,
                                 QDockWidget
                                 )
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.PyQt.QtCore import Qt
from qgis.core import QgsCoordinateReferenceSystem
from qgis.gui import QgsDockWidget
from Units.Rotation import rotation_to_azimuth_degrees
from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from FlightPath.Widgets.Components.AccelerationInput import AccelerationInput
from FlightPath.Widgets.Components.CRSAwareCoordinateInput import CRSAwareCoordinateInput

from FlightPath.PositionData import PositionData


class CoordinateDataPanel(QgsDockWidget):
    """A panel for displaying coordinate data."""

    def __init__(self, crs: QgsCoordinateReferenceSystem = QgsCoordinateReferenceSystem("EPSG:3006"), parent=None):
        """Initialize the CoordinateDataPanel.
        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.setWindowTitle("Coordinate Data")

        self.current_crs = crs

        self.setAllowedAreas(
            Qt.BottomDockWidgetArea |
            Qt.LeftDockWidgetArea |
            Qt.RightDockWidgetArea
        )
        self.setFeatures(QDockWidget.DockWidgetMovable)
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        layout = QFormLayout()
        self.main_widget.setLayout(layout)

        self.t = QLineEdit()
        self.t.setMaxLength(10)
        self.t.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.t.setText(str(0))
        self.t.setEnabled(False)

        pos_layout = QHBoxLayout()
        pos_layout.addWidget(QLabel("T"))
        pos_layout.addWidget(self.t)

        self.crs_aware_coordinate_input = CRSAwareCoordinateInput(crs)
        self.crs_aware_coordinate_input.set_enabled(False)
        pos_layout.addWidget(QLabel("Position"))

        pos_layout.addWidget(self.crs_aware_coordinate_input)

        layout.addRow(pos_layout)

        self.velocity_input = VelocityInput(0)
        layout.addRow("Velocity", self.velocity_input)
        self.velocity_input.setEnabled(False)

        self.acceleration_input = AccelerationInput(0)
        layout.addRow("Acceleration", self.acceleration_input)
        self.acceleration_input.setEnabled(False)

        self.course_input = QLineEdit()
        self.course_input.setMaxLength(10)
        self.course_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.course_input.setText(str(0))
        self.course_input.setEnabled(False)

        self.banking_angle_input = QLineEdit()
        self.banking_angle_input.setMaxLength(10)
        self.banking_angle_input.setValidator(
            QDoubleValidator(-1000, 1000, 10))
        self.banking_angle_input.setText(str(0))
        self.banking_angle_input.setEnabled(False)
        layout.addRow("Banking Angle", self.banking_angle_input)

        layout.addRow("Course", self.course_input)
        self.course_input.setEnabled(False)

        self.set_crs(crs)

    def set_crs(self, crs: QgsCoordinateReferenceSystem):
        """Set the coordinate reference system."""
        self.crs = crs
        self.crs_aware_coordinate_input.set_crs(crs)
        self.crs_aware_coordinate_input.set_enabled(False)

    def set_input(self, position_data: PositionData | None = None):
        """Set the input values for the panel."""

        if position_data is None:
            self.clear()
            return

        self.t.setText(f"{position_data.t:.1f}")

        self.crs_aware_coordinate_input.set_data(position_data.pos)

        self.velocity_input.set_input(position_data.velocity)
        self.acceleration_input.set_input(position_data.acceleration)
        self.course_input.setText(
            f"{rotation_to_azimuth_degrees(position_data.rotation):.1f}")

    def clear(self):
        self.t.setText("0")
        self.acceleration_input.clear()
        self.velocity_input.clear()
        self.course_input.setText("0")
        self.crs_aware_coordinate_input.clear()

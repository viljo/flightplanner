
from qgis.PyQt.QtWidgets import (QFormLayout,
                                 QHBoxLayout,
                                 QLabel,
                                 QLineEdit,
                                 QWidget,
                                 QDockWidget,
                                 QLabel
                                 )
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.PyQt.QtCore import Qt
from qgis.core import QgsCoordinateReferenceSystem
from qgis.gui import QgsDockWidget
from Units.Rotation import rotation_around_y_degrees, rotation_to_azimuth_degrees
from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from FlightPath.Widgets.Components.AccelerationInput import AccelerationInput
from FlightPath.PositionData import PositionData


class XYZWidget(QWidget):
    """A widget for displaying XYZ coordinates."""

    def __init__(self, parent=None):
        """Initialize the XYZWidget.
        Args:s
            label (str): The label for the widget.
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.x_input = QLineEdit()
        self.x_input.setMaxLength(10)
        self.x_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.x_input.setText(str(0))
        self.x_input.setEnabled(False)
        self.layout.addWidget(QLabel("X"))
        self.layout.addWidget(self.x_input)

        self.y_input = QLineEdit()
        self.y_input.setMaxLength(10)
        self.y_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.y_input.setText(str(0))
        self.y_input.setEnabled(False)

        self.layout.addWidget(QLabel("Y"))
        self.layout.addWidget(self.y_input)

        self.z_input = QLineEdit()
        self.z_input.setMaxLength(10)
        self.z_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.z_input.setText(str(0))
        self.z_input.setEnabled(False)

        self.layout.addWidget(QLabel("Z"))
        self.layout.addWidget(self.z_input)

    def set_data(self, position_data: PositionData):
        """Set the data for the widget.
        Args:
            data (np.ndarray): The data to set.
        """
        self.x_input.setText(str(position_data.pos[0]))
        self.y_input.setText(str(position_data.pos[1]))
        self.z_input.setText(str(position_data.pos[2]))

    def clear(self):
        """Clear the widget."""
        self.x_input.setText(str(0))
        self.y_input.setText(str(0))
        self.z_input.setText(str(0))


class LatLongAltWidget(QWidget):
    """A widget for displaying latitude, longitude, and altitude."""

    def __init__(self, parent=None):
        """Initialize the LatLongAltWidget.
        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.lat_input = QLineEdit()
        self.lat_input.setMaxLength(10)
        self.lat_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.lat_input.setText(str(0))
        self.lat_input.setEnabled(False)
        self.layout.addWidget(QLabel("Lat"))
        self.layout.addWidget(self.lat_input)

        self.long_input = QLineEdit()
        self.long_input.setMaxLength(10)
        self.long_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.long_input.setText(str(0))
        self.long_input.setEnabled(False)
        self.layout.addWidget(QLabel("Long"))
        self.layout.addWidget(self.long_input)

        self.alt_input = QLineEdit()
        self.alt_input.setMaxLength(10)
        self.alt_input.setEnabled(False)
        self.alt_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.alt_input.setText(str(0))
        self.layout.addWidget(QLabel("Alt"))
        self.layout.addWidget(self.alt_input)

    def set_data(self, lat: float, long: float, alt: float):
        """Set the data for the widget.
        Args:
            data (np.ndarray): The data to set.
        """
        self.lat_input.setText(str(lat))
        self.long_input.setText(str(long))
        self.alt_input.setText(str(alt))

    def set_enabled(self, enabled: bool):
        self.lat_input.setEnabled(enabled)
        self.long_input.setEnabled(enabled)
        self.alt_input.setEnabled(enabled)

    def clear(self):
        self.lat_input.setText(str(0))
        self.long_input.setText(str(0))
        self.alt_input.setText(str(0))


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

        self.xyz_widget = XYZWidget()
        pos_layout.addWidget(self.xyz_widget)
        self.lat_long_alt_widget = LatLongAltWidget()
        self.lat_long_alt_widget.setVisible(False)
        pos_layout.addWidget(self.lat_long_alt_widget)

        layout.addRow(pos_layout)

        self.velocity_input = VelocityInput(0)
        self.velocity_input.setEnabled(False)
        layout.addRow("Velocity", self.velocity_input)

        self.acceleration_input = AccelerationInput(0)
        layout.addRow("Acceleration", self.acceleration_input)
        self.acceleration_input.setEnabled(False)

        self.course_input = QLineEdit()
        self.course_input.setMaxLength(10)
        self.course_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self.course_input.setText(str(0))
        self.course_input.setEnabled(False)

        angle_layout = QHBoxLayout()
        self.banking_angle_input = QLineEdit()
        self.banking_angle_input.setMaxLength(10)
        self.banking_angle_input.setValidator(
            QDoubleValidator(-1000, 1000, 10))
        self.banking_angle_input.setText(str(0))
        self.banking_angle_input.setEnabled(False)
        angle_layout.addWidget(QLabel("Banking Angle"))
        angle_layout.addWidget(self.banking_angle_input)

        angle_layout.addWidget(QLabel("Course"))
        angle_layout.addWidget(self.course_input)
        self.course_input.setEnabled(False)

        self.heading_input = QLineEdit()
        self.heading_input.setMaxLength(10)
        self.heading_input.setValidator(
            QDoubleValidator(-1000, 1000, 10))
        self.heading_input.setText(str(0))
        self.heading_input.setEnabled(False)
        angle_layout.addWidget(QLabel("Heading"))
        angle_layout.addWidget(self.heading_input)

        self.pitch_input = QLineEdit()
        self.pitch_input.setMaxLength(10)
        self.pitch_input.setValidator(
            QDoubleValidator(-1000, 1000, 10))
        self.pitch_input.setText(str(0))
        self.pitch_input.setEnabled(False)
        angle_layout.addWidget(QLabel("Pitch"))
        angle_layout.addWidget(self.pitch_input)
        layout.addRow(angle_layout)

    def set_crs(self, crs: QgsCoordinateReferenceSystem):
        """Set the coordinate reference system."""
        self.current_crs = crs

    def set_input(self, position_data: PositionData | None = None):
        """Set the input values for the panel."""

        if position_data is None:
            self.clear()
            return

        self.t.setText(f"{position_data.t:.1f}")

        if self.current_crs.authid() == "EPSG:4979":
            # translate to lat long altitude
            self.lat_long_alt_widget.set_data(
                position_data.pos[0], position_data.pos[1], position_data.pos[2])
            self.lat_long_alt_widget.setVisible(True)
            self.xyz_widget.setVisible(False)
        else:
            self.xyz_widget.set_data(position_data)
            self.xyz_widget.setVisible(True)
            self.lat_long_alt_widget.setVisible(False)

        self.velocity_input.set_input(position_data.velocity)
        self.acceleration_input.set_input(position_data.acceleration)
        self.course_input.setText(
            f"{rotation_to_azimuth_degrees(position_data.rotation):.1f}")

        self.heading_input.setText(
            f"{rotation_to_azimuth_degrees(position_data.rotation):.1f}")

        self.pitch_input.setText(
            f"{rotation_around_y_degrees(position_data.rotation):.1f}")

    def clear(self):
        self.t.setText("0")
        self.acceleration_input.clear()
        self.velocity_input.clear()
        self.course_input.setText("0")
        self.xyz_widget.clear()
        self.lat_long_alt_widget.clear()

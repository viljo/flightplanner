import numpy as np
from FlightPath.Widgets.Components.DistanceInput import DistanceInput
from Units.Distance import Distance
from qgis.PyQt.QtWidgets import (
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QWidget,
    QStackedWidget
)
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.core import QgsCoordinateReferenceSystem, QgsPoint


def _input_fields_to_qgs_point(x_input: QLineEdit, y_input: QLineEdit, z_input: QLineEdit) -> QgsPoint:
    """Convert input fields to a QgsPoint.
    Args:
        x_input (QLineEdit): The input field for the x coordinate.
        y_input (QLineEdit): The input field for the y coordinate.
        z_input (QLineEdit): The input field for the z coordinate.
    Returns:
        QgsPoint: The point represented by the input fields.
    """
    x_text = x_input.text()
    y_text = y_input.text()
    z_text = z_input.text()

    if x_text == "":
        x_text = "0"
    if y_text == "":
        y_text = "0"
    if z_text == "":
        z_text = "0"

    return QgsPoint(
        float(x_text),
        float(y_text),
        float(z_text),
    )


class XYZWidget(QWidget):
    """A widget for displaying XYZ coordinates."""

    def __init__(self, parent=None):
        """Initialize the XYZWidget.
        Args:s
            label (str): The label for the widget.
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self._layout = QHBoxLayout()
        self.setLayout(self._layout)
        self._x_input = QLineEdit()
        self._x_input.setMaxLength(10)
        self._x_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._x_input.setText(str(0))
        self._layout.addWidget(QLabel("X"))
        self._layout.addWidget(self._x_input)

        self._y_input = QLineEdit()
        self._y_input.setMaxLength(10)
        self._y_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._y_input.setText(str(0))

        self._layout.addWidget(QLabel("Y"))
        self._layout.addWidget(self._y_input)

        self._z_input = QLineEdit()
        self._z_input.setMaxLength(10)
        self._z_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._z_input.setText(str(0))

        self._layout.addWidget(QLabel("Z"))
        self._layout.addWidget(self._z_input)

    def set_data(self, position_data: np.ndarray):
        """Set the data for the widget.
        Args:
            data (np.ndarray): The data to set.
        """
        self._x_input.setText(str(position_data[0]))
        self._y_input.setText(str(position_data[1]))
        self._z_input.setText(str(position_data[2]))

    def clear(self):
        """Clear the widget."""
        self._x_input.setText(str(0))
        self._y_input.setText(str(0))
        self._z_input.setText(str(0))

    def set_enabled(self, enabled: bool):
        self._x_input.setEnabled(enabled)
        self._y_input.setEnabled(enabled)
        self._z_input.setEnabled(enabled)

    def isEnabled(self) -> bool:
        return self._x_input.isEnabled() and self._y_input.isEnabled() and self._z_input.isEnabled()

    def position(self) -> QgsPoint:
        """Get the position data from the input.
        Returns:
            PositionData: The position data, or QgsPoint(0, 0, 0) if the input is invalid.
        """
        if not self.isEnabled():
            return QgsPoint(0, 0, 0)
        return _input_fields_to_qgs_point(self._x_input, self._y_input, self._z_input)


class LatLongAltWidget(QWidget):
    """A widget for displaying latitude, longitude, and altitude."""

    def __init__(self, parent=None):
        """Initialize the LatLongAltWidget.
        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self._layout = QHBoxLayout()
        self.setLayout(self._layout)
        self._long_input = QLineEdit()
        self._long_input.setMaxLength(10)
        self._long_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._long_input.setText(str(0))
        self._long_input.setEnabled(False)
        self._layout.addWidget(QLabel("Long"))
        self._layout.addWidget(self._long_input)

        self._lat_input = QLineEdit()
        self._lat_input.setMaxLength(10)
        self._lat_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._lat_input.setText(str(0))
        self._lat_input.setEnabled(False)
        self._layout.addWidget(QLabel("Lat"))
        self._layout.addWidget(self._lat_input)

        self._alt_input = QLineEdit()
        self._alt_input.setMaxLength(10)
        self._alt_input.setValidator(QDoubleValidator(-1000, 1000, 10))
        self._alt_input.setText(str(0))
        self._alt_input.setEnabled(False)
        self._layout.addWidget(QLabel("Alt"))
        self._layout.addWidget(self._alt_input)

    def set_data(self, position_data: np.ndarray):
        """Set the data for the widget.
        Args:
            data (np.ndarray): The data to set.
        """

        self._long_input.setText(str(position_data[0]))
        self._lat_input.setText(str(position_data[1]))
        self._alt_input.setText(str(position_data[2]))

    def set_enabled(self, enabled: bool):
        """Set the enabled state of the widget."""
        self._long_input.setEnabled(enabled)
        self._lat_input.setEnabled(enabled)
        self._alt_input.setEnabled(enabled)

    def isEnabled(self) -> bool:
        """Check if the widget is enabled."""
        return self._lat_input.isEnabled() and self._long_input.isEnabled() and self._alt_input.isEnabled()

    def clear(self):
        self._lat_input.setText(str(0))
        self._long_input.setText(str(0))
        self._alt_input.setText(str(0))

    def position(self) -> QgsPoint:
        """Get the position data from the input.
        Returns:
            PositionData | None: The position data, or QgsPoint(0, 0, 0) if the input is invalid.
        """
        if not self.isEnabled():
            return QgsPoint(0, 0, 0)
        return _input_fields_to_qgs_point(self._long_input, self._lat_input, self._alt_input)


class CRSAwareCoordinateInput(QWidget):
    """A panel for displaying coordinate data."""

    def __init__(self, point: QgsPoint | None, crs: QgsCoordinateReferenceSystem = QgsCoordinateReferenceSystem("EPSG:3006"),
                 xyz_widget: XYZWidget | None = None,
                 lat_long_alt_widget: LatLongAltWidget | None = None,
                 parent=None):
        """Initialize the CRSAwareCoordinateInput.
        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self._current_crs = crs

        self._stacked = QStackedWidget()
        self._xyz_widget = XYZWidget() if xyz_widget is None else xyz_widget
        self._lat_long_alt_widget = LatLongAltWidget() if lat_long_alt_widget is None else lat_long_alt_widget  # nopep8
        self._stacked.addWidget(self._xyz_widget)
        self._stacked.addWidget(self._lat_long_alt_widget)

        layout = QVBoxLayout(self)
        layout.addWidget(self._stacked)
        self.setLayout(layout)

        self.set_crs(crs)
        if point is not None:
            self.set_data(np.array([point.x(), point.y(), point.z()]))
        else:
            self.clear()

    def __xyz_crs(self) -> bool:
        return self._current_crs.authid() in ["EPSG:3006", "EPSG:4258"]

    def set_crs(self, crs: QgsCoordinateReferenceSystem):
        """Set the current CRS.
        Args:
            crs (QgsCoordinateReferenceSystem): The CRS to set.
        """
        self._current_crs = crs

        self._set_current_widget()

    def set_data(self, position_data: np.ndarray | None):
        """Set the input values for the panel.
        Args:
            position_data (PositionData | None, optional): The position data to set. Defaults to None.
        """
        if position_data is None:
            self.clear()
            return

        self._set_current_widget()

        if len(position_data) != 3:
            position_data = np.append(position_data, 0.0)

        widget = self.current_widget()
        p = widget.position()  # to trigger validation
        if np.isnan(position_data[0]):
            position_data[0] = p.x()
        if np.isnan(position_data[1]):
            position_data[1] = p.y()
        if np.isnan(position_data[2]):
            position_data[2] = p.z()

        widget.set_data(position_data)

    def set_enabled(self, enabled: bool):
        self._lat_long_alt_widget.set_enabled(enabled)
        self._xyz_widget.set_enabled(enabled)

    def position(self) -> QgsPoint:
        """
        Get the position data from the input.
        Returns:
            PositionData: The position data, or QgsPoint(0, 0, 0) if the input is invalid.
        """
        return self.current_widget().position()

    def clear(self):
        """Clear the input."""
        self._lat_long_alt_widget.clear()
        self._xyz_widget.clear()

    def _set_current_widget(self):
        if self.__xyz_crs():
            self._stacked.setCurrentWidget(self._xyz_widget)
            self._xyz_widget.set_enabled(True)
            self._lat_long_alt_widget.set_enabled(False)
        else:
            self._stacked.setCurrentWidget(self._lat_long_alt_widget)
            self._lat_long_alt_widget.set_enabled(True)
            self._xyz_widget.set_enabled(False)

    def current_widget(self) -> QWidget:
        """Get the current widget.
        Returns:
            QWidget: The current widget.
        """
        return self._stacked.currentWidget()

    def current_crs(self) -> QgsCoordinateReferenceSystem:
        """Get the current CRS.
        Returns:
            QgsCoordinateReferenceSystem: The current CRS.
        """
        return self._current_crs

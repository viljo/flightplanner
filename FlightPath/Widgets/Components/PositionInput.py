
from qgis.PyQt.QtWidgets import (
    QWidget,
    QFormLayout,
    QLineEdit,
)
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.core import QgsPoint


class PositionInput(QWidget):
    """A widget for editing a Position."""

    def __init__(self, point: QgsPoint | None, parent=None):
        """
        Initialize the PositionInput.
        """
        super().__init__(parent)
        self.layout = QFormLayout()
        self.setLayout(self.layout)
        if point is None:
            point = QgsPoint(0, 0, 0)
        self.x_input = QLineEdit(f"{point.x(): 5.5f}")
        self.x_input.setValidator(QDoubleValidator(0, 10000, 5))
        self.layout.addRow("X", self.x_input)
        self.y_input = QLineEdit(f"{point.y(): 5.5f}")
        self.y_input.setValidator(QDoubleValidator(0, 10000, 5))
        self.layout.addRow("Y", self.y_input)
        self.z_input = QLineEdit(f"{point.z() if point.is3D() else 0: 5.5f}")
        self.z_input.setValidator(QDoubleValidator(0, 10000, 5))
        self.layout.addRow("Z", self.z_input)
        self.current_position = point

    def position(self) -> QgsPoint:
        """
        Get the Position from the input fields.
        Returns:
            Position: The Position from the input fields.
        """
        x_text = self.x_input.text()
        y_text = self.y_input.text()
        z_text = self.z_input.text()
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

    def set_position(self, position: QgsPoint):
        """
        Set the Position in the input fields.
        Args:
            position (Position): The Position to set.
        """
        self.current_position = position
        self.x_input.setText(f"{position.x():5.5f}")
        self.y_input.setText(f"{position.y():5.5f}")
        # use mathematical elevation instead?
        self.z_input.setText(f"{position.z() if position.is3D() else 0:5.5f}")

    def clear(self):
        """
        Clear the input fields.
        """
        self.x_input.setText(f"{0:5.5f}")
        self.y_input.setText(f"{0:5.5f}")
        self.z_input.setText(f"{0:5.5f}")

    def set_enabled(self, enabled: bool):
        """
        Set the enabled state of the input fields.
        Args:
            enabled (bool): The enabled state.
        """
        self.x_input.setEnabled(enabled)
        self.y_input.setEnabled(enabled)
        self.z_input.setEnabled(enabled)

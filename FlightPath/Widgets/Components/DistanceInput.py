
from qgis.PyQt.QtGui import QValidator
from qgis.PyQt.QtWidgets import QLineEdit, QWidget, QComboBox, QHBoxLayout
from Units.Distance import Distance


class DistanceInput(QWidget):
    """
    A widget that allows the user to input a distance value.
    """

    def __init__(self, validator: QValidator, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout()
        self.setLayout(layout)
        self.setContentsMargins(0, 0, 0, 0)
        self.distance_input = QLineEdit()
        self.distance_input.setValidator(validator)
        self.distance_input.setText("0")

        self.unit_input = QComboBox()
        self.unit_input.addItems([str(u) for u in Distance.Unit])

        layout.addWidget(self.distance_input)
        layout.addWidget(self.unit_input)

    def clear(self):
        """Clear the input."""
        self.distance_input.clear()
        self.unit_input.setCurrentIndex(0)

    def get_distance(self) -> Distance:
        """Get the distance value."""
        input = self.distance_input.text()
        if input == "":
            return Distance(0, Distance.Unit.M)
        return Distance(float(input), Distance.Unit(self.unit_input.currentText()))

    def set_distance(self, distance: Distance):
        """Set the distance value."""
        self.distance_input.setText(f"{distance.value:.2f}")
        self.unit_input.setCurrentText(str(distance.unit))

    def set_enabled(self, enabled: bool):
        """Set the enabled state of the widget."""
        self.distance_input.setEnabled(enabled)
        self.unit_input.setEnabled(enabled)

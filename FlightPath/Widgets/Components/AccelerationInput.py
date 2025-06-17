from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtGui import QIntValidator
from qgis.PyQt.QtWidgets import QLineEdit, QComboBox, QHBoxLayout
from Units.Acceleration import Acceleration


class AccelerationInput(QHBoxLayout):
    """A widget to input velocities"""
    editingFinished = pyqtSignal()
    textChanged = pyqtSignal(str)

    def __init__(self, default_value: int = 100, parent=None):
        super().__init__(parent)

        self.acceleration_input = QLineEdit(str(default_value))
        self.acceleration_input.setText(str(default_value))
        self.acceleration_input.setValidator(QIntValidator(-10000, 10000))
        self.selection = QComboBox()
        self.selection.addItems([str(v) for v in Acceleration.Unit])
        self.addWidget(self.acceleration_input)
        self.addWidget(self.selection)
        self.acceleration_input.editingFinished.connect(self.editingFinished)
        self.acceleration_input.textChanged.connect(self.textChanged)

    def clear(self):
        """Clear widget state."""
        self.set_input(Acceleration(0))

    def set_input(self, value: Acceleration):
        """Set input data."""
        self.acceleration_input.setText(str(value.value))
        self.selection.setCurrentIndex(Acceleration.Unit.__index__(value.unit))

    def is_zero(self) -> bool:
        """Return True if input is empty or value is not 0."""
        v = self.acceleration_text()
        if v == "-":
            return False
        return v != 0 if v and int(v) != 0 else True

    def acceleration_text(self) -> str:
        """Return input raw text."""
        return self.acceleration_input.text()

    def acceleration(self) -> Acceleration:
        """
        Return acceleration

        Returns:
            Acceleration: the input
        """
        if not self.acceleration_input.isEnabled() and not self.selection.isEnabled():
            return Acceleration(0)

        v = self.acceleration_input.text()
        if not v:
            return Acceleration(0)

        return Acceleration(int(v), Acceleration.Unit(self.selection.currentIndex()))

    def setEnabled(self, enabled: bool) -> None:
        """Enable or disable widget."""
        self.selection.setEnabled(enabled)
        self.acceleration_input.setEnabled(enabled)

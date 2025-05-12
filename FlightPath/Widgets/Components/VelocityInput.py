from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtGui import QIntValidator
from qgis.PyQt.QtWidgets import QLineEdit, QComboBox, QHBoxLayout
from Units.Velocity import Velocity


class VelocityInput(QHBoxLayout):
    """A widget to input velocities"""
    editingFinished = pyqtSignal()
    textChanged = pyqtSignal(str)

    def __init__(self, default_value: int = 100, parent=None):
        super().__init__(parent)

        self.velocity_input = QLineEdit(str(default_value))
        self.velocity_input.setText(str(default_value))
        self.velocity_input.setValidator(QIntValidator(-10000, 10000))
        self.selection = QComboBox()
        self.selection.addItems([str(v) for v in Velocity.Unit])
        self.addWidget(self.velocity_input)
        self.addWidget(self.selection)
        self.velocity_input.editingFinished.connect(self.editingFinished)
        self.velocity_input.textChanged.connect(self.textChanged)

    def clear(self):
        """Clear widget state."""
        self.set_input(Velocity(0))

    def set_input(self, value: Velocity):
        """Set input data."""
        self.velocity_input.setText(str(value.value))
        self.selection.setCurrentIndex(Velocity.Unit.__index__(value.unit))
        self.setEnabled(True)

    def is_zero(self) -> bool:
        """Return True if input is empty or value is not 0."""
        v = self.velocity_text()
        if v == "-":
            return False
        return v != 0 if v and int(v) != 0 else True

    def velocity_text(self) -> str:
        """Return input raw text."""
        return self.velocity_input.text()

    def velocity(self) -> Velocity:
        """
        Return velocity

        Returns:
            Velocity: the input
        """
        if not self.velocity_input.isEnabled() and not self.selection.isEnabled():
            return Velocity(0)

        v = self.velocity_input.text()
        if not v:
            return Velocity(0)

        return Velocity(int(v), Velocity.Unit(self.selection.currentIndex()))

    def setEnabled(self, enabled: bool) -> None:
        """Enable or disable widget."""
        self.selection.setEnabled(enabled)
        self.velocity_input.setEnabled(enabled)

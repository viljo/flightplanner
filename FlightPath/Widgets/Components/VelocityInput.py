import math
from qgis.PyQt.QtCore import pyqtSignal, QLocale
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.PyQt.QtWidgets import QLineEdit, QComboBox, QHBoxLayout
from Units.Velocity import Velocity


class VelocityInput(QHBoxLayout):
    """A widget to input velocities"""
    editingFinished = pyqtSignal()
    textChanged = pyqtSignal(str)

    def __init__(self, default_value: float = 100, parent=None):
        super().__init__(parent)

        self.velocity_input = QLineEdit(str(default_value))
        self.velocity_input.setText(str(default_value))
        validator = QDoubleValidator(-10000, 10000, 2)
        validator.setNotation(QDoubleValidator.StandardNotation)
        validator.setLocale(QLocale(QLocale.English, QLocale.UnitedStates))

        self.velocity_input.setValidator(validator)
        self.selection = QComboBox()
        self.selection.addItems([str(v) for v in Velocity.Unit])
        self.current_velocity = Velocity(default_value)
        self.addWidget(self.velocity_input)
        self.addWidget(self.selection)
        self.velocity_input.editingFinished.connect(self.editingFinished)
        self.velocity_input.textChanged.connect(self.textChanged)

        self.selection.currentIndexChanged.connect(self.__unitChanged)

    def clear(self):
        """Clear widget state."""
        self.set_input(Velocity(0))

    def set_input(self, value: Velocity):
        """Set input data."""
        self.current_velocity = value
        self.__set_input_fields(value)

    def __set_input_fields(self, value: Velocity):
        self.velocity_input.setText(f"{value.value:.2f}")
        self.selection.setCurrentIndex(Velocity.Unit.__index__(value.unit))

    def is_zero(self) -> bool:
        """Return True if input is empty or value is not 0."""
        v = self.velocity_text()
        if v == "-":
            return False
        return v != 0 if v and math.isclose(float(v), 0) else True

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

        return Velocity(float(v), Velocity.Unit(self.selection.currentIndex()))

    def setEnabled(self, enabled: bool) -> None:
        """Enable or disable widget."""
        self.selection.setEnabled(enabled)
        self.velocity_input.setEnabled(enabled)

    def __unitChanged(self, index: int):
        """Update velocity unit."""
        v = self.velocity()
        v_last = 0
        match v.unit:
            case Velocity.Unit.MS:
                v_last = self.current_velocity.as_meters_per_second()
            case Velocity.Unit.FS:
                v_last = self.current_velocity.as_feet_per_second()
            case Velocity.Unit.KPH:
                v_last = self.current_velocity.as_kilometers_per_hour()
            case Velocity.Unit.KNOTS:
                v_last = self.current_velocity.as_knots()
            case Velocity.Unit.MPH:
                v_last = self.current_velocity.as_miles_per_hour()
        self.__set_input_fields(
            Velocity(v_last, v.unit))

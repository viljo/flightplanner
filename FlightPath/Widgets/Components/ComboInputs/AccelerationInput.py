from FlightPath.Widgets.Components.ComboInputs.ComboInput import ComboInput
from qgis.PyQt.QtGui import QDoubleValidator
from Units.Acceleration import Acceleration


class AccelerationInput(ComboInput):
    """A widget to input velocities"""

    def __init__(self, default_value: int = 100, parent=None):
        validator = QDoubleValidator(-10000, 10000, 2)
        super().__init__(Acceleration, default_value, validator, parent)

    def set_acceleration(self, a: Acceleration):
        self.set_value(a)

    def acceleration(self) -> Acceleration:
        return self.get_value()

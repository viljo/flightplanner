from FlightPath.Widgets.Components.ComboInputs.ComboInput import ComboInput
from qgis.PyQt.QtGui import QDoubleValidator
from Units.Velocity import Velocity


class VelocityInput(ComboInput):
    """
    A widget to input velocities
    """

    def __init__(self, default_value: float = 100, parent=None):
        validator = QDoubleValidator(-10000, 10000, 2)
        super().__init__(Velocity, default_value, validator, parent)

    def set_velocity(self, v: Velocity):
        self.set_value(v)

    def get_velocity(self) -> Velocity:
        return self.get_value()

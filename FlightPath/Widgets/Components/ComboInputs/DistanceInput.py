
from FlightPath.Widgets.Components.ComboInputs.ComboInput import ComboInput
from qgis.PyQt.QtGui import QDoubleValidator
from Units.Distance import Distance


class DistanceInput(ComboInput):
    """
    A widget that allows the user to input a distance value.
    """

    def __init__(self, default_value: float = 0, parent=None):
        validator = QDoubleValidator(0, 1000000, 2)
        super().__init__(Distance, default_value, validator, parent)

    def set_distance(self, d: Distance):
        self.set_value(d)

    def get_distance(self) -> Distance:
        return self.get_value()

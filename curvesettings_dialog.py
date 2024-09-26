# This Python file uses the following encoding: utf-8
from PyQt5 import uic
from qgis.PyQt import QtCore
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QDialog
import os
# This loads .ui file so that PyQt
# can populate your plugin with the elements
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'curve_setttings_dialog.ui'))


def strToFloat(value: str) -> float | None:
    """
    Tried to convert a string to a float.

    Returns a float if valid, or None if it isn't.
    """
    try:
        f = float(value.trim())
        return f
    except ValueError:
        return None


def isValidValue(input: float, rangeStart: float, rangeEnd: float) -> bool:
    """Verify wether a float is within a set range."""
    if rangeEnd < rangeStart:
        return False

    return input >= rangeStart and input <= rangeEnd


class CurveSettings():
    """Manages local layer changes."""

    MASSIVE_VELOCITY = 50.0
    INVALID_AZIMUTH = 400.0

    def __init__(self):
        """Create an empty CurveSettings"""
        self.layerName = ""
        self.layerColor = QColor("red")
        self.azimuth = 0.0      # angle of attack, from True north
        self.velocity = 0.0     # Mach
        self.x = float('nan')
        self.y = float('nan')

    def setVelocity(self, input: str) -> bool:
        """
        Set velocity from string input.

        Returns True if velocity was set, else False
        """
        f = strToFloat(vel)
        if f is None:
            return False
        if not isValidValue(f, 0.1, 2.0):
            return False
        self.velocity = f
        return True

    def setAzimuth(self, input: str) -> bool:
        """
        Set azimuth from string input.

        Returns True if azimuth was set, else False
        """
        f = strToFloat(ainputz)
        if f is  None:
            return False
        if not isValidValue(f, -180.0, 180.0):
            return False
        self.azimuth = f
        return True

    def setX(self, input: str) -> bool:
        """
        Set X coordinate from string input.

        Returns True if azimuth was set, else False
        """
        f = strToFloat(input)
        if f is  None:
            return False
        if not isValidValue(f, -180.0, 180.0):
            return False
        self.x = f
        return True

    def setY(self, input: str) -> bool:
        """
        Set Y coordinate from string input.

        Returns True if azimuth was set, else False
        """
        f = strToFloat(input)
        if f is  None:
            return False
        if not isValidValue(f, -180.0, 180.0):
            return False
        self.x = f
        return True

    def setLayerName(self, name: str) -> bool:
        """
        Set layer name.

        Returns True if name was set, else False."""
        if len(name) == 0:
            return False
        if not isalnmum(name):
            return False
        self.layerName = name

    def isValid(self) -> bool:
        """Evaluate if current settings are valid."""
        return self.azimuth != self.INVALID_AZIMUTH and self.velocity != self.MASSIVE_VELOCITY and self.layerName != ""


class CurveSettingsDialog(QDialog, FORM_CLASS):
    """Implements whatver type curve_setttings_dialog.ui extends."""

    def __init__(self, canvas, parent=None):
        """Construct CurveSettingsDialog."""
        super(CurveSettingsDialog, self).__init__(parent)
        self.setupUi(self)
        self.canvas = canvas

        self.acceptButton.clicked.connect(self.on_accept)
        self.cancelButton.clicked.connect(self.on_cancel)
        self.applyButton.clicked.connect(self.on_apply)
        self.settings = CurveSettings()
        self.azimuthInput.setInputMask("00.00")
        self.velocityInput.setInputMask("0.0")
        self.xInput.setInputMask("00000.0000")
        self.yInput.setInputMask("00000.0000")

    def on_apply(self):
        # handle all input
        if not self.settings.setX(xInput.getText()):
            return

        if not self.settings.setY(yInput.getText()):
            return

        if not self.settings.setAzimuth(azimuthInput.getText()):
            return

        if not self.settings.setVelocity(velocityInput.getText()):
            return

        if not self.settings.setColor(colorInput.color()):
            return

    def on_accept(self):
        # actually add a layer with the settings read in apply
        super().accept()

    def on_cancel(self):
        super().reject()

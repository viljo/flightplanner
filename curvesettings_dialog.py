# This Python file uses the following encoding: utf-8
from PyQt5 import uic
from qgis.PyQt import QtCore
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QDialog
import os
import curve_settings_dialog_ui
from FlightPath import CurveParameters, CurveDirection
import math
# This loads .ui file so that PyQt
# can populate your plugin with the elements
FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'curve_settings_dialog.ui'))


def strToFloat(value: str) -> float | None:
    """
    Tried to convert a string to a float.

    Returns a float if valid, or None if it isn't.
    """
    try:
        f = float(value)
        return f
    except ValueError:
        return None

def strToInt(value: str) -> int | None:
    """
    Tried to convert a string to an int.

    Returns an int if valid, or None if it isn't.
    """
    try:
        i = int(value)
        return i
    except ValueError:
        return None

def isValidValue(input: float, rangeStart: float, rangeEnd: float) -> bool:
    """Verify wether a float is within a set range."""
    if rangeEnd < rangeStart:
        return False

    return input >= rangeStart and input <= rangeEnd


class CurveSettings():
    """Manages local layer changes."""

    MASSIVE_VELOCITY = 500.0
    INVALID_AZIMUTH = 400.0

    def __init__(self):
        """Create an empty CurveSettings."""
        self.layerName = ""
        self.layerColor = QColor("red")
        self.azimuth = 0.0      # angle of attack, from True north
        self.velocity = 0.0     # Mach
        self.start_time: int = 0
        self.duration: int = 0
        self.valid = False
        self.direction = CurveDirection.NONE
        self.banking_angle = 0.0

    def setVelocity(self, input: str) -> bool:
        """
        Set velocity from string input.

        Returns True if velocity was set, else False
        """
        f = strToFloat(input)
        if f is None:
            return False
        if not isValidValue(f, 0.1, 2.0):
            return False
        self.velocity = f
        return True

    def setStartTime(self, input: str) -> bool:
        """
        Set time from string input.

        Returns True if time was set, else False
        """
        f = strToFloat(input)
        if f is None:
            return False
        if not isValidValue(f, 0.0, 2000.0):
            return False
        self.start_time = int(f)
        return True

    def setEndTime(self, input: str) -> bool:
        """
        Set time from string input.

        Returns True if time was set, else False
        """
        f = strToFloat(input)
        if f is None:
            return False
        if not isValidValue(f, 0.0, 2000.0):
            return False
        self.end_time = int(f)
        return True

    def setBankingAngle(self, input: str) -> bool:
        """
        Set azimuth from string input.

        Returns True if azimuth was set, else False
        """
        f = strToFloat(input)
        if f is None:
            return False
        if not isValidValue(f, 0, 60.0):
            return False
        self.banking_angle = f
        return True

    def setAzimuth(self, input: str) -> bool:
        """
        Set azimuth from string input.

        Returns True if azimuth was set, else False
        """
        f = strToFloat(input)
        if f is None:
            return False
        if not isValidValue(f, 0.0, 360.0):
            return False
        self.azimuth = math.radians(f)
        return True

    def setStart(self, input: str) -> bool:
        """
        Set X coordinate from string input.

        Returns True if start time was set, else False
        """
        f = strToInt(input)
        if f is None:
            return False
        self.start_time = f
        return True

    def setDuration(self, input: str) -> bool:
        """
        Set Y coordinate from string input.

        Returns True if end time was set, else False
        """
        f = strToInt(input)
        if f is None:
            return False
        self.duration = f
        return True

    def setLayerName(self, name: str) -> bool:
        """
        Set layer name.

        Returns True if name was set, else False.
        """
        if len(name) == 0:
            return False
        if not name.isalnum():
            return False
        self.layerName = name

    def setColor(self, color: QColor) -> bool:
        """
        Set layer color.

        Returns True if color was set, else False.
        """
        self.layerColor = color
        return True

    def setDirection(self, direction: CurveDirection) -> bool:
        """
        Set direction of the curve.

        Returns True if direction was set, else False.
        """
        self.direction = direction
        return True


class CurveSettingsDialog(QDialog, curve_settings_dialog_ui.Ui_Dialog):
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
        self.bankingInput.setInputMask("00.00")
        self.velocityInput.setInputMask("0.0")
        self.azimuthInput.setInputMask("000.0")
        self.startInput.setInputMask("000")
        self.durationInput.setInputMask("000")
        self.startInput.setText("0")
        self.durationInput.setText("100")
        self.colorInput.setColor(QColor("red"))
        self.bankingInput.setText("0.0")
        self.velocityInput.setText("1.0")
        self.azimuthInput.setText("0.0")
        self.buttonGroup.setId(self.noTurn, CurveDirection.NONE)
        self.buttonGroup.setId(self.leftTurn, CurveDirection.LEFT)
        self.buttonGroup.setId(self.rightTurn, CurveDirection.RIGHT)
        self.buttonGroup.button(CurveDirection.NONE).setChecked(True)
        self.on_button_group_clicked(self.buttonGroup.checkedButton())
        self.layerNameInput.setText("Curve")

        self.buttonGroup.buttonClicked.connect(self.on_button_group_clicked)

    def on_apply(self):
        """Apply settings to the layer.

        Note: This is not the same as accepting the dialog.
        Input is handled here, but the dialog is not closed.
        """
        # handle all input
        self.settings.valid = False
        if not self.settings.setStart(self.startInput.text()):
            print("start failed")
            return

        if not self.settings.setDuration(self.durationInput.text()):
            print("end failed")
            return

        if self.settings.duration <= 0:
            print("duration failed")
            return

        if not self.settings.setBankingAngle(self.bankingInput.text()):
            print("banking failed")
            return

        if not self.settings.setVelocity(self.velocityInput.text()):
            print("velocity failed")
            return

        if not self.settings.setColor(self.colorInput.color()):
            print("color failed")
            return

        if not self.settings.setDirection(self.buttonGroup.checkedId()):
            print("direction failed")
            return

        if not self.settings.setAzimuth(self.azimuthInput.text()):
            print("azimuth failed")
            return

        self.settings.valid = True

    def on_button_group_clicked(self, button):
        """Handle button group clicks."""
        noTurnChecked = (self.buttonGroup.id(button) == CurveDirection.NONE)
        self.bankingLabel.setEnabled(not noTurnChecked)
        self.bankingInput.setEnabled(not noTurnChecked)
        if noTurnChecked:
            self.bankingInput.setText("0.0")

    def on_accept(self):
        """
        Accept the dialog.

        Note: This is not the same as applying the settings.
        Won't close the dialog if settings are invalid.
        """
        # actually add a layer with the settings read in apply
        if not self.settings.valid:
            return
        self.cd = CurveParameters(self.settings.velocity, self.settings.start_time, self.settings.duration, self.settings.banking_angle, self.settings.direction, self.settings.azimuth)
        super().accept()

    def on_cancel(self):
        """Cancel the dialog."""
        super().reject()

    def setCurveData(self, cd: CurveParameters, color: QColor = QColor("red")):
        """Set the dialog to display the given curve data."""
        self.cd = cd
        self.bankingInput.setText(str(cd.banking_angle))
        self.velocityInput.setText(str(cd.speed))
        self.startInput.setText(str(cd.start_time))
        self.durationInput.setText(str(cd.duration))
        self.colorInput.setColor(color)
        self.buttonGroup.button(cd.direction).setChecked(True)
        self.azimuthInput.setText(str(math.degrees(cd.heading)))

    def isValid(self) -> bool:
        """Check that current settings are valid."""
        return self.settings.valid

import math
from qgis.PyQt.QtGui import (QDoubleValidator)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout, QRadioButton, QFormLayout,
                                 QLineEdit, QButtonGroup)
from FlightPath import FlightEvent

class PlanarDirectionInput(QFormLayout):
    """A form for inputting planar direction."""

    selectionChanged = pyqtSignal(FlightEvent.Direction)

    def __init__(self, parent=None):
        """Initialize the PlanarDirectionInput.

        Args:
            parent: (QWidget | None)
        """
        super().__init__(parent)
        self.left_turn = QRadioButton("Left")
        self.right_turn = QRadioButton("Right")
        self.no_turn = QRadioButton("Straight")

        self.banking_angle = QLineEdit()
        self.banking_angle.setMaxLength(3)
        self.banking_angle.setValidator(QDoubleValidator(0, 60, 2))
        self.banking_angle.setPlaceholderText("0.0")
        self.banking_angle.setEnabled(False)

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.left_turn)
        self.button_group.addButton(self.no_turn)
        self.button_group.addButton(self.right_turn)

        self.button_layout = QHBoxLayout()
        self.button_layout.addWidget(self.left_turn)
        self.button_layout.addWidget(self.no_turn)
        self.button_layout.addWidget(self.right_turn)

        self.button_group.setId(self.left_turn, FlightEvent.Direction.LEFT)
        self.button_group.setId(self.right_turn, FlightEvent.Direction.RIGHT)
        self.button_group.setId(self.no_turn, FlightEvent.Direction.NONE)

        self.no_turn.setChecked(True)

        self.button_group.buttonClicked.connect(self.__update_direction)
        self.addRow("Direction:", self.button_layout)
        self.addRow("Banking Angle [deg]:", self.banking_angle)
    
    def __update_direction(self, button):
        """Callback for addon radio group clicks."""
        turnSelected = self.button_group.id(button) != FlightEvent.Direction.NONE
        self.banking_angle.setEnabled(turnSelected)
        if not turnSelected:
            self.banking_angle.clear()
        self.selectionChanged.emit(FlightEvent.Direction(self.button_group.id(button)))

    def direction(self) -> tuple[float, FlightEvent.Direction]:
        buttonId = self.button_group.checkedId()
        if buttonId == FlightEvent.Direction.NONE:
            return (
                0,
                buttonId
            )
        banking_angle = self.banking_angle.text()
        if not banking_angle:
            raise ValueError("Please supply a banking angle")
        return (
            float(self.banking_angle.text().replace(",", ".")),
            FlightEvent.Direction(self.button_group.checkedId())
            )

    def set_input(self, value:float, direction: FlightEvent.Direction):
        self.button_group.button(direction).setChecked(True)
        self.banking_angle.setText(f"{math.degrees(value):1.2f}")

    def direction_text(self) -> str:
        return self.button_group.button(self.button_group.checkedId()).text()

    def clear(self):
        self.banking_angle.setEnabled(False)
        self.setEnabled(True)
        self.set_input(0.0, FlightEvent.Direction.NONE)

    def setEnabled(self, enabled: bool):
        self.left_turn.setEnabled(enabled)
        self.right_turn.setEnabled(enabled)
        self.no_turn.setEnabled(enabled)

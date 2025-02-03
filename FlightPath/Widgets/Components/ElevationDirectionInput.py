from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout, QRadioButton, QFormLayout,
                                 QLineEdit, QButtonGroup)
from FlightPath import FlightEvent

class ElevationDirectionInput(QFormLayout):
    """A form for inputting elevation direction."""

    selectionChanged = pyqtSignal(FlightEvent.Direction)
    def __init__(self, parent=None):
        """Initialize the ElevationDirectionInput.

        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.up_turn = QRadioButton("Up")
        self.up_turn.setEnabled(False)

        self.down_turn = QRadioButton("Down")
        self.down_turn.setEnabled(False)

        self.no_turn = QRadioButton("Straight")
        self.no_turn.setEnabled(False)

        self.button_group = QButtonGroup()

        self.button_group.addButton(self.up_turn)
        self.button_group.addButton(self.no_turn)
        self.button_group.addButton(self.down_turn)

        self.elevation_change_input = QLineEdit()
        self.elevation_change_input.setMaxLength(5)
        self.elevation_change_input.setValidator(QIntValidator(-10000, 10000))
        self.elevation_change_input.setPlaceholderText("0.0")
        self.elevation_change_input.setEnabled(False)

        self.radio_button_layout = QHBoxLayout()
        self.radio_button_layout.addWidget(self.up_turn)
        self.radio_button_layout.addWidget(self.no_turn)
        self.radio_button_layout.addWidget(self.down_turn)

        self.button_group.setId(self.up_turn, FlightEvent.Direction.UP)
        self.button_group.setId(self.down_turn, FlightEvent.Direction.DOWN)
        self.button_group.setId(self.no_turn, FlightEvent.Direction.NONE)

        self.button_group.buttonClicked.connect(self.__update_direction)

        self.no_turn.setChecked(True)
        self.addRow("Type:", self.radio_button_layout)
        self.addRow("Elevation change [m]:", self.elevation_change_input)

    def __update_direction(self, button):
        """Callback for radio button clicks."""
        turnChecked = self.button_group.id(button) != FlightEvent.Direction.NONE
        self.elevation_change_input.setEnabled(turnChecked)
        if not turnChecked:
            self.elevation_change_input.clear()
        self.selectionChanged.emit(FlightEvent.Direction(self.button_group.id(button)))
    
    def direction(self) -> FlightEvent.Direction:
        return  FlightEvent.Direction(self.checkedId())

    def set_input(self, value:str, direction:FlightEvent.Direction) -> None:
        self.set_direction(direction)
        self.elevation_change_input.setText(value)

    def set_direction(self, direction: FlightEvent.Direction) -> None:
        self.button(direction).setChecked(True)

    def direction_text(self) -> str:
        return self.button(self.checkedId()).text()
    
    def clear(self):
        self.no_turn.setChecked(True)
        self.elevation_change_input.setEnabled(False)
        self.elevation_change_input.clear()

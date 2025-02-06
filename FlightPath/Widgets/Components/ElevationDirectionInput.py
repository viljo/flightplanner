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

        self.down_turn = QRadioButton("Down")

        self.no_turn = QRadioButton("Straight")

        self.button_group = QButtonGroup()

        self.button_group.addButton(self.up_turn)
        self.button_group.addButton(self.no_turn)
        self.button_group.addButton(self.down_turn)

        self.elevation_change_input = QLineEdit()
        self.elevation_change_input.setMaxLength(5)
        self.elevation_change_input.setValidator(QIntValidator(-10000, 10000))
        self.elevation_change_input.setText("0")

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

    def direction(self) -> tuple[int, FlightEvent.Direction]:
        """
        Return the elevation change direction of the input.
        Returns:
            tuple[int, FlightEvent.Direction]: The direction and elevation change of the input.
        """
        if not self.elevation_change_input.isEnabled():
            return (0, FlightEvent.Direction.NONE)
        if self.elevation_change_input.text() == "":
            return (0, FlightEvent.Direction.NONE)

        return  (int(self.elevation_change_input.text()), FlightEvent.Direction(self.button_group.checkedId()))

    def set_input(self, value:int, direction:FlightEvent.Direction) -> None:
        """Set the input value and direction of the ElevationDirectionInput widget."""
        self.set_direction(direction)
        self.elevation_change_input.setText(str(value))

    def set_direction(self, direction: FlightEvent.Direction) -> None:
        """
        Set the `direction` of the ElevationDirectionInput widget.
        I.e select the radio button mapped to the `direction`.\
        """
        self.button_group.button(direction).setChecked(True)

    def direction_text(self) -> str:
        """Return the text of the currently selected radio button."""
        return self.button_group.button(self.checkedId()).text()

    def clear(self):
        """Resets the state of the ElevationDirectionInput widget to its default state."""
        self.set_input(0, FlightEvent.Direction.NONE)
        self.setEnabled(True)
        self.elevation_change_input.setEnabled(False)

    def setEnabled(self, enabled: bool) -> None:
        """
        Enables or disables the ElevationDirectionInput widget.
        Args:
            enabled (bool): True to enable the widget, False to disable it.
        """
        self.up_turn.setEnabled(enabled)
        self.down_turn.setEnabled(enabled)
        self.no_turn.setEnabled(enabled)

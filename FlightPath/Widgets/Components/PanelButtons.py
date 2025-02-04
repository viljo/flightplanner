from enum import Flag, auto
from qgis.PyQt.QtCore import (Qt, pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout, QPushButton)
class PanelButtons(QHBoxLayout):
    """A horizontal layout with save, cancel and remove buttons."""
    accepted = pyqtSignal()
    removed = pyqtSignal()
    cancelled = pyqtSignal()

    class Buttons(Flag):
        """A flag field used to add specific buttons to the panel."""
        ACCEPT = auto()
        CANCEL = auto()
        REMOVE = auto()

    def __init__(self, flags: Buttons = Buttons.ACCEPT | Buttons.CANCEL):
        """Initialize PanelButtons.

        Args:
            flags (Buttons): What buttons to show by default in the panel.
                             Default is Buttons.ACCEPT | Buttons.CANCEL
        """
        super().__init__()
        self.initial_flags = flags
        self.visible_buttons = flags
        self.save_button = QPushButton("Create")
        self.remove_button = QPushButton("Remove")
        self.cancel_button = QPushButton("Cancel")
        self.addWidget(self.save_button)
        self.addWidget(self.remove_button)
        self.addWidget(self.cancel_button)
        self.save_button.setVisible(self.Buttons.ACCEPT in self.initial_flags)
        self.remove_button.setVisible(self.Buttons.REMOVE in self.initial_flags)
        self.cancel_button.setVisible(self.Buttons.CANCEL in self.initial_flags)

        self.setAlignment(Qt.AlignRight)
        self.save_button.clicked.connect(self.accepted)
        self.remove_button.clicked.connect(self.removed)
        self.cancel_button.clicked.connect(self.__cancel__)

    def clear(self):
        """Reset buttons to thier original state."""
        self.save_button.setText("Create")
        self.set_button_visible(self.initial_flags, True)

    def set_update_text(self):
        """Change the text of the save button to "Update"."""
        self.save_button.setText("Update")

    def button_is_visible(self, button: Buttons):
        """Check if a button is visible."""
        return button in self.visible_buttons

    def set_button_visible(self, buttons: Buttons, visible:bool):
        """Change visibility of buttons"""

        def visiblility_should_change(button, visible):
            return self.button_is_visible(button) != visible

        def do_change_visibility(button, visible):
            if self.Buttons.ACCEPT == button:
                self.save_button.setVisible(visible)
            elif self.Buttons.REMOVE == button:
                self.remove_button.setVisible(visible)
            elif self.Buttons.CANCEL == button:
                self.cancel_button.setVisible(visible)
            else:
                raise ValueError("Only Save, Remove and Cancel buttons are supported.")
            if visible:
                self.visible_buttons |= button
            else:
                self.visible_buttons ^= button

        for b in buttons:
            if visiblility_should_change(b, visible):
                do_change_visibility(b, visible)

    def __cancel__(self):
        self.clear()
        self.cancelled.emit()
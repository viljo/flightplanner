from enum import Flag, auto
from qgis.PyQt.QtCore import (Qt, pyqtSignal)
from qgis.PyQt.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QWidget,
    QButtonGroup
)


class PanelButtons(QWidget):
    """A horizontal layout with save, cancel, apply and remove buttons."""
    accepted = pyqtSignal()
    removed = pyqtSignal()
    cancelled = pyqtSignal()
    applied = pyqtSignal()  # New signal for Apply button
    reset = pyqtSignal()  # New signal for Reset button

    class Buttons(Flag):
        """A flag field used to add specific buttons to the panel."""
        ACCEPT = auto()
        CANCEL = auto()
        REMOVE = auto()
        APPLY = auto()  # New flag for Apply button
        RESET = auto()  # New flag for Apply button
        ALL = ACCEPT | CANCEL | REMOVE | APPLY | RESET  # Updated ALL flag

    def __init__(self, flags: Buttons = Buttons.ACCEPT | Buttons.CANCEL):
        """Initialize PanelButtons.

        Args:
            flags (Buttons): What buttons to show by default in the panel.
                             Default is Buttons.ACCEPT | Buttons.CANCEL
        """
        super().__init__()
        self.initial_flags = flags
        self.visible_buttons = flags
        layout = QHBoxLayout()
        self.button_group = QButtonGroup()
        self.save_button = QPushButton("Create", self)
        self.remove_button = QPushButton("Remove", self)
        self.cancel_button = QPushButton("Cancel", self)
        self.apply_button = QPushButton("Apply", self)  # New Apply button
        self.reset_button = QPushButton("Reset", self)  # New Apply button
        self.button_group.addButton(self.save_button)
        self.button_group.addButton(self.remove_button)
        # Add Apply button to group
        self.button_group.addButton(self.apply_button)
        # Add Reset button to group
        self.button_group.addButton(self.reset_button)
        self.button_group.setId(self.save_button, self.Buttons.ACCEPT.value)
        self.button_group.setId(self.remove_button, self.Buttons.REMOVE.value)
        self.button_group.setId(self.cancel_button, self.Buttons.CANCEL.value)
        # Set ID for Apply button
        self.button_group.setId(self.apply_button, self.Buttons.APPLY.value)
        # Set ID for Reset button
        self.button_group.setId(self.reset_button, self.Buttons.RESET.value)

        layout.addWidget(self.save_button)
        layout.addWidget(self.apply_button)  # Add Apply button to layout
        layout.addWidget(self.reset_button)  # Add Reset button to layout
        layout.addWidget(self.remove_button)
        layout.addWidget(self.cancel_button)

        for b in self.Buttons.ALL:
            self.button_group.button(b.value).setVisible(False)

        for b in self.initial_flags:
            self.button_group.button(b.value).setVisible(True)

        layout.setAlignment(Qt.AlignRight)
        self.setLayout(layout)
        self.save_button.clicked.connect(self.accepted)
        self.remove_button.clicked.connect(self.removed)
        self.cancel_button.clicked.connect(self.__cancel__)
        # Connect Apply button to signal
        self.apply_button.clicked.connect(self.applied)
        # Connect Reset button to signal
        self.reset_button.clicked.connect(self.reset)

    def clear(self):
        """Reset buttons to thier original state."""
        self.save_button.setText("Create")
        self.set_buttons_visible(self.initial_flags, True)

    def set_update_text(self):
        """Change the text of the save button to "Update"."""
        self.save_button.setText("Update")

    def button_is_visible(self, button: Buttons):
        """Check if a button is visible."""
        return button in self.visible_buttons

    def set_buttons_visible(self, buttons: Buttons, visible: bool):
        """Change visibility of buttons"""

        def visiblility_should_change(button, visible):
            return self.button_is_visible(button) != visible

        for b in buttons:
            if visiblility_should_change(b, visible):
                self.button_group.button(b.value).setVisible(visible)
                if visible:
                    self.visible_buttons |= b
                else:
                    self.visible_buttons ^= b

    def __cancel__(self):
        self.clear()
        self.cancelled.emit()

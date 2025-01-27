from qgis.PyQt.QtCore import (Qt, pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout,QPushButton)

class SaveCancelBox(QHBoxLayout):
    """A horizontal layout with save and cancel buttons."""
    accepted = pyqtSignal()
    cancelled = pyqtSignal()
    def __init__(self):
        super().__init__()
        self.save_button = QPushButton("Create")
        self.cancel_button = QPushButton("Cancel")
        self.addWidget(self.save_button)
        self.addWidget(self.cancel_button)
        self.setAlignment(Qt.AlignRight)
        self.save_button.clicked.connect(self.accepted)
        self.cancel_button.clicked.connect(self.__cancel__)

    def clear(self):
        """Reset button texts to thier original state."""
        self.save_button.setText("Create")

    def set_modify_text(self):
        self.save_button.setText("Update")

    def __cancel__(self):
        self.clear()
        self.cancelled.emit()
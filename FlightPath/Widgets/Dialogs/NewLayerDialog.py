from qgis.PyQt.QtWidgets import QDialogButtonBox, QLineEdit, QMessageBox, QLabel
from qgis.gui import QgsDialog
# from qgis.PyQt.QtCore import pyqtSignal


class NewLayerDialog(QgsDialog):
    """A dialog for adding a new layer."""

    def __init__(self, parent=None):
        super().__init__(parent, buttons=QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.setWindowTitle("Add Layer")
        self.layer_name_input = QLineEdit(self)
        self.layer_name_input.setFocus()
        self.layer_name_input.returnPressed.connect(self.accept)
        layerTitle = QLabel("Layer Name", self)
        layout = self.layout()
        assert layout is not None
        layout.addWidget(layerTitle)
        layout.addWidget(self.layer_name_input)

    def get_layer_name(self) -> str:
        """Get the layer name."""
        return self.layer_name_input.text()

    def set_focus(self) -> None:
        """Set focus to the layer name input."""
        self.layer_name_input.setFocus()

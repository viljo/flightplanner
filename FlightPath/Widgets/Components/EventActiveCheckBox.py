from qgis.PyQt.QtWidgets import QCheckBox

class EventActiveCheckBox(QCheckBox):
    """A checkbox for setting the active state of a flight event."""
    def __init__(self, parent = None):
        super().__init__(parent)
        self.setEnabled(False)

    def clear(self):
        """Reset widget original states."""
        self.setEnabled(False)
        self.setChecked(False)

    def set_active(self, active: bool) -> None:
        """Activate widget."""
        self.setChecked(active)
        self.setEnabled(True)

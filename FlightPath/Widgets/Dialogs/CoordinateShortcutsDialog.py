from dataclasses import dataclass

from qgis.PyQt.QtWidgets import QTableWidget, QTableWidgetItem, QHBoxLayout, QPushButton, QHeaderView
from qgis.core import QgsPointXY
from qgis.gui import QgsDialog
from qgis.PyQt.QtCore import pyqtSignal


@dataclass
class CoordinateShortcut():
    name: str
    point: QgsPointXY
    crs: str

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "point": {
                "x": self.point.x(),
                "y": self.point.y()
            },
            "crs": self.crs
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'CoordinateShortcut':
        return cls(
            data["name"],
            QgsPointXY(
                float(data["point"]["x"]),
                float(data["point"]["y"])
            ),
            data["crs"]
        )


class CoordinateShortcutsDialog(QgsDialog):
    shortcutsChanged = pyqtSignal(object)
    """A dialog for coordinate shortcuts."""

    def __init__(self, shortcuts: list[CoordinateShortcut] = [], parent=None):
        """Initialize the dialog."""
        super().__init__(parent)
        self.setWindowTitle("Coordinate Shortcuts")
        self.shortcuts = []
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(
            ["Name", "X", "Y", "CRS"])
        self.set_shortcuts(shortcuts)

        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Add button to add rows
        self.add_row_button = QPushButton("Add Row")
        self.add_row_button.clicked.connect(self._add_empty_row)
        self.table_widget.itemChanged.connect(
            self.on_table_item_changed)  # Connect signal

        layout = self.layout()
        assert layout is not None
        layout.addWidget(self.table_widget)
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.add_row_button)
        layout.addLayout(button_layout)

        self.setMinimumWidth(600)

    def _add_empty_row(self, unused_checked):
        new_row_idx = self.table_widget.rowCount()
        self.table_widget.blockSignals(True)
        self.table_widget.insertRow(new_row_idx)
        self.table_widget.setItem(new_row_idx, 0, QTableWidgetItem(""))
        self.table_widget.setItem(new_row_idx, 1, QTableWidgetItem(""))
        self.table_widget.setItem(new_row_idx, 2, QTableWidgetItem(""))
        self.table_widget.setItem(
            new_row_idx, 3, QTableWidgetItem("EPSG:3006"))

        self.table_widget.blockSignals(False)

    def set_shortcuts(self, shortcuts: list[CoordinateShortcut] = []):
        """Set the coordinate shortcuts for the dialog.
        Args:
            shortcuts (list[CoordinateShortcut]): The list of coordinate shortcuts.
        """
        self.shortcuts = shortcuts
        self.table_widget.blockSignals(
            True)  # Prevent signal emission during setup
        self.table_widget.setRowCount(0)  # Clear existing rows
        for row, sc in enumerate(shortcuts):
            self.table_widget.insertRow(row)
            self.table_widget.setItem(row, 0, QTableWidgetItem(sc.name))
            self.table_widget.setItem(
                row, 1, QTableWidgetItem(f"{sc.point.x():.5f}"))
            self.table_widget.setItem(
                row, 2, QTableWidgetItem(f"{sc.point.y():.5f}"))
            self.table_widget.setItem(row, 3, QTableWidgetItem(f"{sc.crs}"))
        self.table_widget.blockSignals(False)  # Re-enable signals

    def on_table_item_changed(self, item):
        new_coords = []
        for row in range(self.table_widget.rowCount()):
            try:
                name = self.table_widget.item(row, 0).text()
                x = float(self.table_widget.item(row, 1).text())
                y = float(self.table_widget.item(row, 2).text())
                crs = self.table_widget.item(row, 3).text()
            except (ValueError, AttributeError):
                return  # Skip rows with invalid data
            new_coords.append(CoordinateShortcut(name, QgsPointXY(x, y), crs))
        self.shortcuts = new_coords
        self.shortcutsChanged.emit(self.shortcuts)

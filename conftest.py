import pytest
from qgis.PyQt.QtWidgets import QApplication


@pytest.fixture()
def qapp():
    """Create a QApplication instance."""
    app = QApplication(['', '-platform', 'offscreen'])
    yield app

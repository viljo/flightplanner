import pytest
from qgis.PyQt.QtWidgets import QApplication

@pytest.fixture(scope="session")
def qapp():
    app = QApplication(['', '-platform', 'offscreen'])
    yield app
import pytest
from qgis.PyQt.QtWidgets import QApplication
import os
import platform
from dotenv import load_dotenv


def pytest_configure():
    env_file = ".env.windows" if platform.system() == "Windows" else ".env.linux"
    load_dotenv(env_file)


@pytest.fixture(scope="session")
def qapp():
    """Create a QApplication instance."""
    app = QApplication(['', '-platform', 'offscreen'])
    yield app

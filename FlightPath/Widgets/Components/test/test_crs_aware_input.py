from hmac import new
from FlightPath.Widgets.Components.CRSAwareCoordinateInput import CRSAwareCoordinateInput
from FlightPath.Widgets.Components.CRSAwareCoordinateInput import XYZWidget
from FlightPath.Widgets.Components.CRSAwareCoordinateInput import LatLongAltWidget
import pytest
from qgis.core import QgsCoordinateReferenceSystem, QgsPoint
import numpy as np


@pytest.fixture
def default_XYZWidget(qapp):
    """Fixture for XYZWidget."""
    widget = XYZWidget()
    yield widget


@pytest.fixture
def default_LatLongAltWidget(qapp):
    """Fixture for LatLongAltWidget."""
    widget = LatLongAltWidget()
    yield widget


@pytest.fixture
def crs_aware_coordinate_input(qapp, default_LatLongAltWidget, default_XYZWidget):
    """Fixture for CRSAwareCoordinateInput."""
    crs = QgsCoordinateReferenceSystem("EPSG:3006")
    widget = CRSAwareCoordinateInput(QgsPoint(0, 0, 0), crs, default_XYZWidget, default_LatLongAltWidget)  # nopep8
    yield widget


def validate_point(point: QgsPoint, expected: np.ndarray):
    assert point is not None
    assert point.x() == expected[0]
    assert point.y() == expected[1]
    assert point.z() == expected[2]


def test_initial_state(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test the initial state of the widget."""
    assert crs_aware_coordinate_input.current_crs().authid() == "EPSG:3006"
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_set_point(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test setting a point."""
    test_point = np.array([100.0, 200.0, 50.0])
    crs_aware_coordinate_input.set_data(test_point)
    point = crs_aware_coordinate_input.position()
    validate_point(point, test_point)


def test_clear(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test clearing the input."""
    test_point = np.array([100.0, 200.0, 50.0])
    crs_aware_coordinate_input.set_data(test_point)
    crs_aware_coordinate_input.clear()
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_set_crs(crs_aware_coordinate_input: CRSAwareCoordinateInput, default_LatLongAltWidget: LatLongAltWidget, default_XYZWidget: XYZWidget):
    """Test changing the CRS."""
    new_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    crs_aware_coordinate_input.set_crs(new_crs)
    assert crs_aware_coordinate_input.current_crs() == new_crs
    # Ensure the widget type is updated
    assert crs_aware_coordinate_input.current_widget() == default_LatLongAltWidget  # nopep8

    another_crs = QgsCoordinateReferenceSystem("EPSG:3006")
    crs_aware_coordinate_input.set_crs(another_crs)
    assert crs_aware_coordinate_input.current_crs() == another_crs
    # Ensure the widget type is updated
    assert crs_aware_coordinate_input.current_widget() == default_XYZWidget  # nopep8


def test_set_data_with_nan_sets_axis_to_zero(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test handling of invalid input."""
    invalid_point = np.array([np.nan, 200.0, np.nan])
    crs_aware_coordinate_input.set_data(invalid_point)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 200.0, 0.0]))


def test_set_data_with_only_x_y_nan_sets_z_to_zero(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test handling of invalid input."""
    invalid_point = np.array([50.0, 60.0])

    crs_aware_coordinate_input.set_data(invalid_point)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([50.0, 60.0, 0.0]))


def test_set_data_with_none_clears_input(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test setting data to None clears the input."""
    test_point = np.array([100.0, 200.0, 50.0])
    crs_aware_coordinate_input.set_data(test_point)
    crs_aware_coordinate_input.set_data(None)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_set_enabled_with_false_disables_all_inputs(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test disabling the widget."""
    widget = crs_aware_coordinate_input.current_widget()
    assert widget.isEnabled()
    crs_aware_coordinate_input.set_enabled(False)
    assert not widget.isEnabled()


def test_get_position_from_disabled_widget_returns_zero(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test getting position from a disabled widget."""
    crs_aware_coordinate_input.set_enabled(False)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))
    new_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    crs_aware_coordinate_input.set_crs(new_crs)
    crs_aware_coordinate_input.set_enabled(False)

    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_get_position_from_lat_long_alt_widget(crs_aware_coordinate_input: CRSAwareCoordinateInput, default_LatLongAltWidget: LatLongAltWidget):
    """Test getting position from LatLongAltWidget."""
    new_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    crs_aware_coordinate_input.set_crs(new_crs)
    widget = crs_aware_coordinate_input.current_widget()
    assert widget == default_LatLongAltWidget  # nopep8

    widget.set_data(np.array([18.0686, 59.3293, 100.0]))

    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([18.0686, 59.3293, 100.0]))

    widget.set_enabled(False)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_get_position_from_empty_fields(crs_aware_coordinate_input: CRSAwareCoordinateInput, default_LatLongAltWidget: LatLongAltWidget):  # nopep8
    """Test getting position from empty fields."""
    new_crs = QgsCoordinateReferenceSystem("EPSG:4326")
    crs_aware_coordinate_input.set_crs(new_crs)
    widget = crs_aware_coordinate_input.current_widget()
    assert widget == default_LatLongAltWidget  # nopep8

    widget._long_input.setText("")
    widget._lat_input.setText("")
    widget._alt_input.setText("")

    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))

    new_crs = QgsCoordinateReferenceSystem("EPSG:3006")
    crs_aware_coordinate_input.set_crs(new_crs)
    widget = crs_aware_coordinate_input.current_widget()
    assert widget == crs_aware_coordinate_input._xyz_widget
    widget._x_input.setText("")
    widget._y_input.setText("")
    widget._z_input.setText("")
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))


def test_set_data_with_all_nan_sets_all_to_zero(crs_aware_coordinate_input: CRSAwareCoordinateInput):
    """Test handling of invalid input."""
    invalid_point = np.array([np.nan, np.nan, np.nan])
    crs_aware_coordinate_input.set_data(invalid_point)
    point = crs_aware_coordinate_input.position()
    validate_point(point, np.array([0.0, 0.0, 0.0]))

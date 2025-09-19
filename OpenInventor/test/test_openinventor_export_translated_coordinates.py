import numpy as np
from pyproj import CRS, Transformer
from qgis.core import (QgsPointXY)

from OpenInventor.OpenInventor import Node, Property

WGS84_xyh = CRS.from_epsg(3857)  # WGS 84 Pseudo-Mercator
WGS84_deg = CRS.from_epsg(4326)  # WGS 84
SWEREF99_geo = CRS.from_epsg(4378)  # SWEREF 99 geocentric


def test_export_translated_coordinates_from_WGS84_xyh_to_SWEREF99_GEO():

    transformer = Transformer.from_crs(WGS84_xyh,
                                       SWEREF99_geo, always_xy=True)
    # Create a test Node
    node = Node("TestNode")

    node.add_property(
        Property("point", [2145564.36305, 9968163.104023, 3000]))
    node.transform_coordinates(transformer)
    for prop in node.properties:
        if prop.name == "point":
            # format is [y, z, x]
            assert np.allclose(prop.value, [847952.930077509, 5821631.693706382, 2424909.620613631], rtol=1e-5), "Coordinates should be transformed to SWEREF99_GEO"  # nopep8


def test_export_translated_coordinates_from_WGS84_deg_to_SWEREF99_GEO():

    transformer = Transformer.from_crs(WGS84_deg,
                                       SWEREF99_geo, always_xy=True)
    # Create a test Node
    node = Node("TestNode")

    node.add_property(Property("point", [18.4405517, 65.5197922, 3000]))
    node.transform_coordinates(transformer)
    for prop in node.properties:
        if prop.name == "point":
            # format is [y, z, x]
            assert np.allclose(prop.value, [838744.934709, 5784694.40832, 2515414.8473], rtol=1e-5), "Coordinates should be transformed to SWEREF99_GEO"  # nopep8


def test_export_translated_coordinates_from_qgspointxy_SWEREF99_GEO_to_WGS84_xyh_to_wgs84_deg():
    # Create a test Node
    point = QgsPointXY(2424909.620613631, 847952.930077509)

    transformer = Transformer.from_crs(SWEREF99_geo,
                                       WGS84_xyh, always_xy=True)
    x, y, z = transformer.transform(point.x(), point.y(), 5821631.693706382)
    assert np.allclose([x, y, z], [2145564.36305, 9968163.104023, 3000], rtol=1e-5), "Coordinates should be transformed to WGS84 xyh"  # nopep8

    transformer = Transformer.from_crs(WGS84_xyh,
                                       WGS84_deg, always_xy=True)
    x, y, z = transformer.transform(x, y, z)
    assert np.allclose([x, y, z], [19.273932603899805, 66.33147838676584, 3000], rtol=1e-5), "Coordinates should be transformed to WGS84 deg"  # nopep8

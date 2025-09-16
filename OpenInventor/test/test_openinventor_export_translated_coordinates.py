from pyproj import CRS, Transformer
from qgis.core import (QgsPointXY)

from OpenInventor.OpenInventor import Node, Property
from OpenInventor import SWEREF99_GEO


def test_export_translated_coordinates_from_SWEREF99_TM_to_SWEREF99_GEO():

    transformer = Transformer.from_crs(
        "EPSG:3006", SWEREF99_GEO.authid(), always_xy=True)
    # Create a test Node
    node = Node("TestNode")

    node.add_property(
        Property("point", [2428511.153, 848904.036, 667.300]))
    node.transform_coordinates(transformer)
    for prop in node.properties:
        if prop.name == "point":
            print(prop.value)
            assert prop.value == [5352890.18914, 3372898.29477, 809231.16903], "Coordinates should be transformed to SWEREF99_GEO"  # nopep8


def test_export_translated_coordinates_from_WGS84_to_SWEREF99_GEO():

    transformer = Transformer.from_crs(
        "EPSG:4326", SWEREF99_GEO.authid(), always_xy=True)
    # Create a test Node
    node = Node("TestNode")

    node.add_property(Property("point", [18.4405517, 65.5197922, 3000]))
    node.transform_coordinates(transformer)
    for prop in node.properties:
        if prop.name == "point":
            print(prop.value)
            assert prop.value == [2515414.8473, 838744.93471, 5784694.40832], "Coordinates should be transformed to SWEREF99_GEO"  # nopep8


def test_export_translated_coordinates_from_qgspointxy_WGS84_to_SWEREF99_GEO():
    # Create a test Node
    point = QgsPointXY(18.4405517, 65.5197922)

    transformer = Transformer.from_crs(
        CRS.from_epsg(4326), SWEREF99_GEO.authid(), always_xy=True)
    x, y, z = transformer.transform(point.x(), point.y(), 3000)
    assert (x, y, z) == (2515414.847302541, 838744.9347093668, 5784694.408319666), "Coordinates should be transformed to SWEREF99_GEO"  # nopep8

from LocalSweref import LocalSweref,LocalSwerefToQgsPoint
from qgis.core import QgsPoint

def test_calculate_no_offset_sweref():
    x, y, z = 0,0,0
    assert (x,y,z) == LocalSweref(x,y,z,0,0)

def test_calculate_point_no_offest_is_equal():
    x,y,z = 0,0,0
    assert QgsPoint(x,y,z) == LocalSwerefToQgsPoint(x,y,z,0,0)
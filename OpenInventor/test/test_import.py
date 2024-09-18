import OpenInventor as oe
# from GeoJson import GeoJson
from qgis.core
# import geojson
from . import Stripped

def test_import_one_from_geo_json():
    # Manually create a LineString and verify OpenInventor output
    geometry = GeometryCollection([LineString([0.23424, 0.2434, 0.2345345])])
    s = geojson.dumps(geometry)
    g = GeoJson.GeoJson(s)
    o = oe.OpenInventor.fromGeoJson(g)
    assert o.root.nodes[0].name == "Text3"
    # note 0.2345345 is roundade to 6 decimal places. 0.234535!
    assert Stripped(f"{o}") == Stripped("""Separator{ Text3 { coordinates 0.23424 0.2434 0.234535} }""")

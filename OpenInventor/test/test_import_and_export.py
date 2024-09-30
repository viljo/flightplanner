import OpenInventor as oe
# from GeoJson import GeoJson
from qgis.core import QgsColorEffect
from qgis.PyQt.QtGui import QColor
from . import Stripped
data = """Separator {
    DrawStyle {
        linewidth 2.0
    }
    Material{
        emissionColor 0.2 0.4 0.2 
    }
    Coordinate3 {
        points [
            232.454 345.54 567.432,
            235.454 345.12 567.432
        ]
    }
    IndexLineSet {
        coordIndex [
            0
            1
            -1
        ]
    }
}
"""

def test_import_and_export_single_layer():
    o_import = oe.OpenInventor.fromString(data)
    layers = o_import.toVectorLayers()
    assert len(layers) == 1

    o_export = oe.OpenInventor.fromQGisLayers(layers)
    assert o_export == o_import
    assert f"{o_import}" == f"{o_export}"

def test_import_and_export_multiple_layers():
    o_import = oe.OpenInventor.fromString(f"Separator{{{data}\n{data}\n{data}}}")
    layers = o_import.toVectorLayers()
    assert len(layers) == 3

    o_export = oe.OpenInventor.fromQGisLayers(layers)
    
    assert o_export == o_import
    assert f"{o_import}" == f"{o_export}"
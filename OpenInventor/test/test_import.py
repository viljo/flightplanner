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
        emissiveColor 0.2 0.4 0.2 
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
def test_import_single_layer():
    
    o = oe.OpenInventor.fromString(data)
    layers = o.toVectorLayers()
    assert len(layers) == 1
    renderer = layers[0].renderer()
    assert renderer is not None
    effectStack = renderer.paintEffect()
    assert effectStack is not None
    # assert effectStack.count() == 1

    for e in effectStack.effectList():
        if isinstance(e, QgsColorEffect):
            assert e.color() == QColor.fromRgbF(0.2, 0.4, 0.2)
    # assert isinstance(effectStack[0], QgsColorEffect)
    # assert effectStack[0].color() == QColor.fromRgbF(0.2, 0.4, 0.2)

def test_import_multiple_layers():
    d = f"Separator {{{data}\n{data}\n{data}}}"
    o = oe.OpenInventor.fromString(d)
    print(f"{o}")
    layers = o.toVectorLayers()
    assert len(layers) == 3
# pylint: disable=missing-module-docstring
# pylint: disable=missing-function-docstring
import OpenInventor as oi
data = """Separator {
    DrawStyle {
        linewidth 2.0
    }
    Material {
        emissiveColor 0.2 0.4 0.2 
    }
    Coordinate3 {
        point [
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
    o_import = oi.OpenInventor.fromString(data)
    layers = o_import.toVectorLayers()
    assert len(layers) == 1

    o_export = oi.OpenInventor.fromQGisLayers(layers)
    assert o_export == o_import


def test_import_and_export_multiple_layers():
    o_import = oi.OpenInventor.fromString(
        f"Separator{{{data}\n{data}\n{data}}}")
    layers = o_import.toVectorLayers()
    assert len(layers) == 3

    o_export = oi.OpenInventor.fromQGisLayers(layers)

    assert o_export == o_import

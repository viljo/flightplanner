import OpenInventor as oi
import pytest
from typing import List
from . import Stripped

def test_parse_single_object():
    o = oi.OpenInventor.fromString("Separator{}")
    assert Stripped(f"{o}") == "Separator{}"

def test_parse_invalid_object():
    with pytest.raises(ValueError):
        o = oi.OpenInventor.fromString("boo")

def test_parse_with_rotation():
    o = oi.OpenInventor.fromString("Separator{RotationXYZ {axis Z angle 2}}")
    assert Stripped(f"{o}") == Stripped("Separator{RotationXYZ {axis Z angle 2 }}")
    
def test_invalid_char():
    with pytest.raises(ValueError):
        o = oi.OpenInventor.fromString(":Separator{}")

def test_parse_string_field():
    o = oi.OpenInventor.fromString(
"""#Inventor V2.0 ascii

    Separator {
        PerspectiveCamera {
            position 50 50 280
        }
        Text3 {
            string  "undefined"
        }
        RotationXYZ {
            axis    Z
            angle   1.5708
        }
        Text2 {
            string "Test"
            spacing 1
        }
    }""")
    assert o.root.nodes[0].name == "PerspectiveCamera"
    # property values will always be arrays, due to how the text is parsed.
    # view parser.py:12 for further information

    assert o.root.nodes[3].properties[1].value[0] == 1

def test_parse_coordiante_array():
    o = oi.OpenInventor.fromString("""Coordinate3 {
      point [
        0.0000 0.0000 0.0000,
        1.0000 0.0000 0.0000,
        1.0000 1.0000 0.0000,
        0.0000 1.0000 0.0000,
        0.0000 0.0000 1.0000,
        1.0000 0.0000 1.0000,
        1.0000 1.0000 1.0000,
        0.0000 1.0000 1.0000,
      ]
    }""")
    p = o.root.properties[0]
    assert p.name == "point"
    assert isinstance(p.value,list)
    assert p.value[5] == 0.0000
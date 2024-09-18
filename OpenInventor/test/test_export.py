import pytest
import OpenInventor as oi
from . import Stripped


def test_export_node():
    assert "Text3{}" ==  Stripped(f"{oi.Node("Text3")}")


def test_export_with_props():
    o = oi.OpenInventor()
    root = oi.Node("Separator")
    text = oi.Node("Text3")
    text.add_property(oi.Property("string", "something"))
    text.add_property(oi.Property("RotationXYZ", [0.5, 1, 0.5]))
    root.add_property(oi.Property("RotationXYZ", [0.5, 1, 0.5]))
    root.add_node(text)
    o.set_root(root)
    assert Stripped(f"{o}") == Stripped(
"""Separator {
    RotationXYZ 0.5 1 0.5
    Text3 {
        string something
        RotationXYZ 0.5 1 0.5
    }
}""")


def test_export_root():

    o = oi.OpenInventor()
    root = oi.Node("Root")
    child1 = oi.Node("Child1")
    child2 = oi.Node("Child2")

    root.add_node(child1)
    root.add_node(child2)

    o.set_root(root)
    assert Stripped(f"{o}") == "Root{Child1{}Child2{}}"

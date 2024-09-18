# from invconf import GeoJson

from .lexer import lexer
from .parser import parser
from typing import List
from qgis.core import QgsGeometryCollection
import os

type Value = str | int | float | list[float] | list[int]


class Property:
    """A property is used in the OpenInventor contaxt as a member value."""

    def __init__(self, name: str, value: Value) -> None:
        """Create a Property using a name and a Value."""
        self.name = name
        self.value = value

    def __repr__(self, level=0) -> str:
        """Export a Property as string."""
        return f"{"\t"*level}{self.name} {self.value if isinstance(self.value, (int, float, str)) else " ".join([str(v) for v in self.value])}"


class Node():
    """
    Represents an OpenInventor node.

    OpenInventor files contain a single Node as root.
    A Node may contain other Nodes and/or properties.
    """

    def __init__(self, name: str, nodes=None) -> None:
        """Create a Node using a name and optinally a list of Nodes."""
        self.name = name
        if nodes is not None:
            self.nodes = nodes
        else:
            self.nodes = []
        self.properties = []

    def add_node(self, node: 'Node') -> None:
        """Add a node to this node."""
        self.nodes.append(node)

    def add_property(self, prop: Property) -> None:
        """Append a property to this node."""
        self.properties.append(prop)

    def __repr__(self, level=0) -> str:
        """Export a node as string."""
        nodestr = "\n".join([n.__repr__(level+1) for n in self.nodes])
        propstr = "\n".join([p.__repr__(level+1) for p in self.properties])
        ret = f"{"\t" * level}{self.name} {{\n{propstr}\n{nodestr}}}"
        return ret


def GeoJsonToIV(type: str) -> str:
    """Translate GeoJson types to OpenInventor."""
    types = {
        "QgsPoint": "Point",
        "QgsMultiPoint": "Coordinate3",
        "QgsLineString": "Text3",
        "QgsMultiLineString": "Text3",
        "QgsPolygon": "Coordinate3",
        "QgsRectangle": "Coordinate3",
        "QgsMultiPolygon": "Coordinate3"
    }
    if type not in types.keys:
        raise ValueError(f"Invalid Object type {type}")
    return types[type]


class OpenInventor():
    """Used to import and export OpenInventor data."""

    def __init__(self, node: Node = None):
        """Create an OpenInventor object using an optional root node."""
        self.root = node

    def set_root(self, node: Node):
        """Set root node. Over-writes current unconditionally."""
        self.root = node

    @staticmethod
    def fromString(str: str):
        """Create an OpenInventor from a string."""
        lexer.input(str)
        res = parser.parse(str)
        ret = OpenInventor()

        def parseChildren(data) -> Node:
            n = Node(data["kind"])
            for c in data["children"]:
                if c["type"] == "node":
                    n.add_node(parseChildren(c))
                elif c["type"] == "property":
                    n.add_property(Property(c["kind"], c["value"]))
            return n

        if res:
            n = parseChildren(res)
            ret.set_root(n)
        return ret

    @staticmethod
    def fromQGis(collection: QgsGeometryCollection):
        """Create OpenInventor data from a geometry collection."""
        root = Node("Separator")
        collection = collection.segmentize()
        for g in collection:
            coords = Node("Coordinate3")
            coords.add_property(Property("coordinates", [g.x(), g.y(), g.z()]))
            root.add_node(coords)
        return OpenInventor(root)

    # @staticmethod
    # def fromGeoJson(gj: GeoJson):
    #     """Create an OpenInventor from GeoJson data."""
    #     root = Node("Separator")

    #     def generateNode(geo):
    #         def getText(geo):
    #             if ["font", "size", "type"] not in geo["properties"].keys:
    #                 raise ValueError("Invalid text object")
    #             n = Node("Text3")
    #             for p, v in geo["properties"]:
    #                 n.add_property(Property(p, v))
    #             return n
    #         fm = {""}
    #         if "properties" in geo:
    #             for p in "properties":
    #                 print(p)

    #     for c in gj.collection.geometries:
    #         p = Node(GeoJsonToIV(c['type']))
    #         p.add_property(Property("coordinates", c['coordinates']))
    #         root.add_node(p)
    #     o = OpenInventor(root)
    #     return o

    def __repr__(self) -> str:
        """Export data as string."""
        return f"{str(self.root)}"

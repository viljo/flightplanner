from .lexer import lexer
from .parser import parser
from typing import List
from qgis.core import QgsGeometryCollection
from qgis.core import QgsLineString, QgsPoint
from qgis.PyQt.QtWidgets import QWidget
from qgis.PyQt.QtGui import QColor
import os

type Value = str | int | float | list[float] | list[int]

class TimeScaleLineWidget(QgsGeometryCollection):
    """A"""
    def __init__(self, line: QgsLineString, color=QColor("blue")):
        super().__init__()

        # Parameters for the time scale
        self.start_time = 0  # t0, the end of the line
        self.end_time = 200  # t_end, the start of the line
        self.line_length = line.length3D()  # Length of the line in pixels
        self.height = 50  # The vertical height at which the line is drawn
        self.min_tick_interval = 1  # Minimum tick interval (at t0)
        self.max_tick_interval = 30  # Maximum tick interval (at the end of the line)
        self.color = color

        self.setMinimumSize(self.line_length + 50, 100)

    def time_to_pixel(self, t):
        """Convert a time value (from 0 to max_time) to pixel position along the line."""
        return self.line_length - (t / self.max_time) * self.line_length

    def get_tick_interval(self, t):
        """Get the tick interval based on the time, using a progressive scale."""
        # Use a logarithmic or exponential scale for the tick interval progression
        scale_factor = 1 + (math.log(1 + t) / math.log(1 + self.max_time)) * (self.max_tick_interval - self.min_tick_interval)
        return self.min_tick_interval * scale_factor

    def paintEvent(self, event):
        painter = QPainter()
        pen = QPen(self.color, 2)
        painter.setPen(pen)

        # Draw the base line
        start_x = 25  # Starting point (leave some margin)
        end_x = start_x + self.line_length
        painter.drawLine(start_x, self.height, end_x, self.height)

        # Now draw the time ticks along the line
        current_time = 0
        current_pos = end_x  # Start at the end of the line (t0)

        while current_time <= self.max_time:
            # Calculate the current tick interval
            tick_interval = self.get_tick_interval(current_time)

            # Convert the current time to a pixel position
            pixel_pos = self.time_to_pixel(current_time)

            # Draw the tick
            painter.drawLine(pixel_pos + start_x, self.height - 5, pixel_pos + start_x, self.height + 5)

            # Draw the time label for every tick
            painter.drawText(pixel_pos + start_x - 10, self.height + 20, f"{int(current_time)}s")

            # Move to the next tick (increased by the current tick interval)
            current_time += tick_interval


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

    def toLineString(self) -> QgsLineString:
        line = QgsLineString()
        for n in self.root.nodes:
            for p in n.properties:
                if p.name == "points":
                    if isinstance(p.value, list):
                        if len(p.value) % 3 != 0 == len(p.value) > 0:
                            continue
                        iters = int(len(p.value)/3)
                        for index in range(0, iters):
                           line.addVertex(QgsPoint(p.value[index],p.value[index+1],p.value[index+2]))
        return line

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

    def __repr__(self) -> str:
        """Export data as string."""
        return f"{str(self.root)}"

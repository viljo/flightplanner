from .lexer import lexer
from .parser import parser
from typing import List
from qgis.core import QgsGeometryCollection, QgsMapLayer, QgsVectorLayer
from qgis.core import QgsLineString, QgsPoint, QgsColorEffect, QgsFeature, QgsGeometry, QgsLineSymbol, QgsSingleSymbolRenderer
from qgis.PyQt.QtWidgets import QWidget
from qgis.PyQt.QtGui import QColor
import math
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
        indents = f"{"\t"*level}"
        if self.name == "points":
            valuestr = "[\n"
            if not isinstance(self.value, list):
                return  "invalid"
            for i,v in enumerate(self.value):
                if i%3 == 0 and i != 0:
                    valuestr += f",\n{indents}\t{str(v)}"
                elif i == 0:
                    valuestr += f"{indents}\t{str(v)}"
                else:
                    valuestr += f" {str(v)}"
            valuestr += f"\n{indents}]\n"
            return f"{indents}{self.name} {valuestr}"
        elif self.name == "coordIndex":
            if not isinstance(self.value, list) or len(self.value) != 3:
                return "invalid"
            return f"{indents}{self.name} [\n\t{indents}{self.value[0]}\n\t{indents}{self.value[1]}\n\t{indents}{self.value[2]}\n{indents}]"
        return f"{indents}{self.name} {self.value if isinstance(self.value, (int, float, str)) else " ".join([str(v) for v in self.value])}"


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
        if len(self.properties) == 0:
            ret = f"{"\t" * level}{self.name} {{\n{nodestr}{"\t" * level}}}\n"
        else:
            ret = f"{"\t" * level}{self.name} {{\n{propstr}\n{nodestr}{"\t" * level}}}\n"
        return ret

    def toVectorLayers(self) -> list[QgsVectorLayer]:
        line = QgsLineString()
        layers = []
        layer = QgsVectorLayer("LineString", "ImportedLayer", "memory")
        symbol = QgsLineSymbol.createSimple({'color': 'black', 'width': '1'})  # Simple line symbol

        # Create a renderer and set the manually created symbol
        assert symbol is not None
        renderer = QgsSingleSymbolRenderer(symbol)
        layer.setRenderer(renderer)
        lineWidth = 2.0
        color = QColor("red")
        layers.append(layer)

        for n in self.nodes:
            if n.name == "Separator":
                layers.append(n.toVectorLayers())
            else:
                for p in n.properties:
                    if p.name == "points":
                        if isinstance(p.value, list):
                            if len(p.value) % 3 != 0 and  len(p.value) == 0:
                                continue
                            iters = int(len(p.value)/3)
                            for index in range(0, iters):
                                line.addVertex(QgsPoint(p.value[index],p.value[index+1],p.value[index+2]))
                    elif p.name == "emissionColor":
                        color = QColor.fromRgbF(p.value[0], p.value[1], p.value[2])
                    elif p.name == "linewidth":
                        # parsed value is always a list, even if it's a single value
                        lineWidth = float(p.value[0])

        # ce.setColorizeColor(color)
        symbol.setWidth(lineWidth)  # Set the line width
        symbol.setColor(color)  # Apply the color effect to the symbol
        feature = QgsFeature()
        geometry = QgsGeometry.fromPolyline(line.points())
        feature.setGeometry(geometry)

        dp = layer.dataProvider()
        assert dp is not None
        dp.addFeature(feature)

        # Update the layer's extent after adding the feature
        layer.updateExtents()  

        # Set the renderer's symbol with the applied color effect
        layer.triggerRepaint()
        layer.commitChanges()
        # renderer = layer.renderer()
        # assert renderer is not None
        # renderer.setPaintEffect(ce)
     
        return layers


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

    def toVectorLayers(self) -> list[QgsVectorLayer]:
        """Generate QgsVectorLayers from nodes."""
        return self.root.toVectorLayers()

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
    def fromQGisLayers(layers: list[QgsMapLayer]):
        """
        Create OpenInventor from a list of QgsMapLayers.

        Will only use vector layers.
        TODO: Also use sublayers and QgsAnnotationLayers?
        """
        return OpenInventor.fromQGisLayers([l for l in layers if l.type() == QgsMapLayer.LayerType.Vector])

    @staticmethod
    def fromQGisLayer(layer: QgsVectorLayer):
        """
        Create OpenInventor from a QGsVectorLayer.

        Uses all geometries from all layers.
        Returns None if 
            renderer is invalid
            renderer().paintEffect() isnt a QgsColorEffect
            geometries are invalid
        """
        geo = QgsGeometryCollection()
        geo.addGeometries([f.geometry() for f in layer.features()])
        renderer = layer.renderer()
        if renderer is None:
            return None
        pe = renderer.paintEffect()
        if not isinstance(pe , QgsColorEffect):
            return None 

        return OpenInventor.fromQGis(geo, pe.color())

    @staticmethod
    def fromQGis(collection: QgsGeometryCollection, color: QColor=QColor("red"), linewidth: float=2.0):
        """
        Create OpenInventor data from a geometry collection.
        
        Returns None if collection is invalid.
        """
        root = Node("Separator")

        drawstyle = Node("DrawStyle")
        drawstyle.add_property(Property("lineWidth", linewidth))

        colorNode = Node("Material")
        colorNode.add_property(Property("emissionColor",[color.redF(), color.greenF(), color.blueF()]))

        root.add_node(drawstyle)
        root.add_node(colorNode)
        collection = collection.segmentize()
        if collection is None:
            return None

        coords = Node("Coordinate3")
        coordList = []
        for g in collection:
            coordList.append([g.x(), g.y(), g.z()])
        coords.add_property(Property("points", coordList))
        indexLineSet = Node("IndexLineSet")
        indexLineSet.add_property(Property("coordIndex", []))
        root.add_node(indexLineSet)
        root.add_node(coords)
        return OpenInventor(root)

    def __repr__(self) -> str:
        """Export data as string."""
        return f"{str(self.root)}"

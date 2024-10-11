from .lexer import lexer
from .parser import parser
from qgis.core import QgsMapLayer, QgsVectorLayer, QgsRenderContext, QgsLineSymbolLayer, QgsWkbTypes
from qgis.core import QgsLineString, QgsPoint, QgsFeature, QgsGeometry, QgsLineSymbol, QgsSingleSymbolRenderer
from qgis.PyQt.QtWidgets import QWidget
from qgis.PyQt.QtGui import QColor
from collections.abc import Collection

type Value = str | int | float | list[float] | list[int]

class Property:
    """A property is used in the OpenInventor contaxt as a member value."""

    def __init__(self, name: str, value: Value) -> None:
        """Create a Property using a name and a Value."""
        self.name = name
        self.value = value

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Property):
            return NotImplemented
        if self.name != other.name:
            return False
        if isinstance(self.value, Collection):
            if not isinstance(other.value, Collection):
                return False
            if len(self.value) != len(other.value):
                return False
            return self.value == other.value
        else:
            if isinstance(other.value, Collection):
                return False
            return self.value == other.value

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Property):
            return NotImplemented
        return self.name < other.name

    def __repr__(self, level=0) -> str:
        """Export a Property as string."""
        indents = f"{"\t"*level}"
        if self.name == "points":
            valuestr = "[\n"
            if not isinstance(self.value, Collection):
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
            if not isinstance(self.value, Collection) or len(self.value) != 3:
                return f"{indents}{self.name} [\n{indents} invalid\n{indents}]\n"
            return f"{indents}{self.name} [\n {indents}{self.value[0]}\n {indents}{self.value[1]}\n {indents}{self.value[2]}\n{indents}]"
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
        def get_verticies(layer: QgsVectorLayer) -> tuple[Collection[QgsPoint], Collection[int]]:
            """Get all verticies on current layer."""
            coords = []
            features = layer.getFeatures()
            coord_index = []
            current_index = 0
            for feature in features:
                geom = feature.geometry()
                if geom.type() == QgsWkbTypes.LineGeometry:
                    line = geom.constGet().points()
                    print(line)
                    for point in line:
                        if point not in coords:
                            coords.append(point)
                            coord_index.append(current_index)
                            current_index += 1
                    coord_index.append(-1)  # End of this line segment
            return coords, coord_index
        
        def get_symbols(renderer) -> tuple[QColor, float]:
            """
            Get Symbols from renderer.
            
            Retruns a color and a line width.
            Default values are empty QColor and 1.0
            """
            def should_set_color(current: QColor, other: QColor):
                """Closure to check wether the symbol color should be used."""
                return current == QColor() and other != QColor()
            
            line_width = 1.0
            color = QColor()
            if isinstance(renderer, QgsSingleSymbolRenderer):
                symbols = renderer.symbols(QgsRenderContext())

                # Iterate over the symbols and their layers
                for symbol in symbols:
                    for symbol_layer in symbol.symbolLayers():
                        # Check if it's a line symbol layer
                        if isinstance(symbol_layer, QgsLineSymbolLayer):
                            line_width = symbol_layer.width()
                        if should_set_color(color, symbol_layer.color()):
                            color = symbol_layer.color()
            return color, line_width
        
        coords, coord_index = get_verticies(layer)

        renderer = layer.renderer()
        if renderer is None:
            return None
        
        color, line_width = get_symbols(renderer)
        

        return Node.fromQGis(coords, coord_index, color=color, linewidth=line_width)

    @staticmethod
    def fromQGis(coords: Collection[QgsPoint], coord_index: Collection[int], color: QColor=QColor("red"), linewidth: float=1.0):
        """
        Create Node data from a geometry collection.
        
        Returns None if collection is invalid.
        """
        root = Node("Separator")

        drawstyle = Node("DrawStyle")
        drawstyle.add_property(Property("linewidth", linewidth))

        colorNode = Node("Material")
        colorNode.add_property(Property("emissiveColor",[color.redF(), color.greenF(), color.blueF()]))

        root.add_node(drawstyle)
        root.add_node(colorNode)

        coordNode = Node("Coordinate3")
        coordList = []
        for c in coords:
            coordList.extend([c.x(), c.z(), c.y()])
        coordNode.add_property(Property("point", coordList))
        root.add_node(coordNode)

        indexLineSet = Node("IndexLineSet")
        indexLineSet.add_property(Property("coordIndex", coord_index))
        
        root.add_node(indexLineSet)
        return root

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

    def __init__(self, node: Node = Node("Separator")):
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
    def fromQGisLayers(layers: Collection[QgsMapLayer]):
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
        oi = OpenInventor(root)
        if len(vector_layers) == 1:
            n = Node.fromQGisLayer(vector_layers[0])
            if n is not None:
                oi.set_root(n)
        else:
            for l in layers:
                if l.type() == QgsMapLayer.LayerType.Vector:
                    n = Node.fromQGisLayer(l)
                    if n is not None:
                        root.add_node(n)
        return oi

    def __repr__(self) -> str:
        """Export data as string."""
        return f"{str(self.root)}"

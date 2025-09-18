from datetime import date
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from collections.abc import Sequence
import math
from FlightPath.TrackSymbolizer import TrackSymbolizer
from qgis.core import (
    QgsTextFormat,
    QgsAnnotationPointTextItem,
    QgsGeometryCollection,
    QgsMapLayer,
    QgsVectorLayer,
    QgsRenderContext,
    QgsLineSymbolLayer,
    QgsWkbTypes,
    QgsLineString,
    QgsPointXY,
    QgsPoint,
    QgsFeature,
    QgsGeometry,
    QgsLineSymbol,
    QgsSingleSymbolRenderer,
    QgsMapLayerType,
    QgsCoordinateReferenceSystem,
)
from pyproj import CRS, Transformer
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPen
from .lexer import lexer
from .parser import parser

Value = str | int | float | list[float] | list[int]

SWEREF99_GEO = QgsCoordinateReferenceSystem("EPSG:4378")


def text_to_segments(text: str, font: QFont, size=1.0, steps=2) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """
    Convert text into line segments using matplotlib's TextPath.
    Works for multi-character strings.

    Args:
        text (str): The text to convert.
        font (QFont): The font family to use.
        size (float, optional): The font size. Defaults to 1.0.
        steps (int, optional): Number of segments to approximate curves. Defaults to 2.

    Returns:
        list: A list of line segments, each represented as a tuple of two points ((x1, y1), (x2, y2)).
    """
    style = "normal"
    if font.italic():
        style = "italic"
    weight = "normal"
    if font.bold():
        weight = "bold"
    fp = FontProperties(family=font.family(),
                        style=style,
                        weight=weight,
                        size=font.pointSizeF())
    tp = TextPath((0, 0), text, prop=fp, size=size)

    vertices = tp.vertices
    codes = tp.codes

    segments = []
    last_point = None

    for (v, c) in zip(vertices, codes):
        if c == 1:  # MOVETO
            last_point = tuple(v)
        elif c == 2:  # LINETO
            new_point = tuple(v)
            segments.append((last_point, new_point))
            last_point = new_point
        elif c == 79:  # CLOSEPOLY
            pass
        else:
            # Approximate curves (CURVE3 / CURVE4) with straight segments
            new_point = tuple(v)
            if last_point is not None:
                for t in np.linspace(0, 1, steps):
                    p = (
                        (1 - t) * last_point[0] + t * new_point[0],
                        (1 - t) * last_point[1] + t * new_point[1],
                    )
                    if t > 0:
                        segments.append((prev, p))
                    prev = p
                last_point = new_point
    return segments


def get_labels(layer: QgsVectorLayer) -> list[QgsAnnotationPointTextItem]:
    """
    Get all labels on current layer.

    Returns a list of QgsAnnotationPointTextItem.
    """
    labels = []
    features = layer.getFeatures()
    if features is None or not features.isValid():
        return []

    labeling = layer.labeling()
    if labeling is None:
        return []

    settings = labeling.settings()
    if settings is None:
        return []

    f = QgsTextFormat(settings.format())

    feature: QgsFeature = QgsFeature()
    while features.nextFeature(feature):
        if not feature.hasGeometry():
            continue

        attrs: list = feature.attributes()

        if TrackSymbolizer.CATEGORY_MAJOR_TIME_MARKER in attrs:
            value = attrs[1]
        elif TrackSymbolizer.CATEGORY_MINOR_TIME_MARKER in attrs:
            value = attrs[1]
        else:
            continue

        geo = feature.geometry()
        if geo is None or geo.isGeosValid() is False:
            continue
        item = QgsAnnotationPointTextItem(
            str(value), QgsPointXY(QgsLineString(geo.constGet()).startPoint()))
        item.setFormat(f)
        labels.append(item)

    return labels


def get_vertices(layer: QgsVectorLayer) -> tuple[list[QgsPoint], list[int]]:
    """
    Get all vertices on current layer.

    Returns a tuple of a list of QgsPoint and a list of integers.
    """
    coords = []
    features = layer.getFeatures()
    coord_index = []
    current_index = 0
    types = [QgsWkbTypes.Point, QgsWkbTypes.PointZ]
    for feature in features:
        geom = feature.geometry()
        current_type = geom.wkbType()
        if current_type in types:
            point = geom.get()
            if point not in coords:
                coords.append(point)
                coord_index.append(current_index)
                current_index += 1
        else:
            line = geom.get().points()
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


class TimeScaleLineWidget(QgsGeometryCollection):
    """A"""

    def __init__(self, line: QgsLineString, color=QColor("blue")):
        """Create a TimeScaleLineWidget using a QgsLineString."""
        super().__init__()

        # Parameters for the time scale
        self.start_time = 0  # t0, the end of the line
        self.end_time = 200  # t_end, the start of the line
        self.line_length = line.length3D()  # Length of the line in pixels
        self.height = 50  # The vertical height at which the line is drawn
        self.min_tick_interval = 1  # Minimum tick interval (at t0)
        # Maximum tick interval (at the end of the line)
        self.max_tick_interval = 30
        self.color = color

        self.setMinimumSize(self.line_length + 50, 100)

    def time_to_pixel(self, t):
        """Convert a time value (from 0 to max_time) to pixel position along the line."""
        return self.line_length - (t / self.max_time) * self.line_length

    def get_tick_interval(self, t):
        """Get the tick interval based on the time, using a progressive scale."""
        # Use a logarithmic or exponential scale for the tick interval progression
        delta_tick_interval = self.max_tick_interval - self.min_tick_interval
        scale_factor = 1 + (math.log(1 + t) / math.log(1 +
                            self.max_time)) * delta_tick_interval
        return self.min_tick_interval * scale_factor

    def paintEvent(self, event):
        # pylint: disable=unused-argument
        """Paint the time scale line widget."""
        painter = QPainter()
        pen = QPen(self.color, 2)
        painter.setPen(pen)

        # Draw the base line
        start_x = 25  # Starting point (leave some margin)
        end_x = start_x + self.line_length
        painter.drawLine(start_x, self.height, end_x, self.height)

        # Now draw the time ticks along the line
        current_time = 0

        while current_time <= self.max_time:
            # Calculate the current tick interval
            tick_interval = self.get_tick_interval(current_time)

            # Convert the current time to a pixel position
            pixel_pos = self.time_to_pixel(current_time)

            # Draw the tick
            painter.drawLine(pixel_pos + start_x, self.height - 5,
                             pixel_pos + start_x, self.height + 5)

            # Draw the time label for every tick
            painter.drawText(pixel_pos + start_x - 10,
                             self.height + 20, f"{int(current_time)}s")

            # Move to the next tick (increased by the current tick interval)
            current_time += tick_interval


class Property:
    """A property is used in the OpenInventor contaxt as a member value."""

    def __init__(self, name: str, value: Value) -> None:
        """Create a Property using a name and a Value."""
        self.name = name
        self.value = value

    def __eq__(self, other: object) -> bool:
        """Check if two properties are equal.

        Returns False if the objects are different.
        """
        if not isinstance(other, Property):
            return NotImplemented
        if self.name != other.name:
            return False
        if isinstance(self.value, list):
            if not isinstance(other.value, list):
                return False
            if len(self.value) != len(other.value):
                return False
            return self.value == other.value
        else:
            if isinstance(other.value, list):
                return False
            return self.value == other.value

    def __lt__(self, other: object) -> bool:
        """
        Check if a Property is less than another.

        Returns True if self is considered less than the other.
        """
        if not isinstance(other, Property):
            return NotImplemented
        return self.name < other.name

    def __repr__(self, level=0) -> str:
        # pylint: disable=line-too-long
        """Export a Property as string."""
        indents = "\t" * level
        if self.name == "point":
            valuestr = "[\n"
            if not isinstance(self.value, list):
                return "invalid"
            for i, v in enumerate(self.value):
                if i % 3 == 0 and i != 0:
                    valuestr += f",\n\t{indents}{str(v)}"
                elif i == 0:
                    valuestr += f"\t{indents}{str(v)}"
                else:
                    valuestr += f" {str(v)}"
            valuestr += f"\n{indents}]"
            return f"{indents}{self.name} {valuestr}"
        elif self.name == "coordIndex":
            if not isinstance(self.value, list):
                return f"{indents}{self.name} [\n{indents} invalid\n{indents}]\n"
            values = ""
            at_line_end = False
            for i, v in enumerate(self.value):
                at_line_end = v == -1
                if i == len(self.value) - 1:
                    values += f"{v}"
                else:
                    values += f"{v}, "
                if at_line_end:
                    values += f"\n{indents}\t"
            return f"{indents}{self.name} [\n\t{indents}{values}\n{indents}]"
        return f"{indents}{self.name} {self.value}" if isinstance(self.value, (
            int, float, str)) else f"{indents}{self.name} {' '.join(map(str, self.value))}"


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
        self.comment = ""

    def __eq__(self, other: object) -> bool:
        """
        Check if two nodes are equal.

        Returns False if the objects are different."""
        if not isinstance(other, Node):
            return NotImplemented

        if self.name != other.name:
            return False
        if len(self.nodes) != len(other.nodes):
            return False
        if len(self.properties) != len(other.properties):
            return False

        if self.properties.sort() != other.properties.sort():
            return False

        return self.nodes.sort() == other.nodes.sort()

    def __lt__(self, other: object) -> bool:
        """
        Check if this Node is less than the oother.

        Returns True if self is considered less than the other.
        """
        if not isinstance(other, Node):
            return NotImplemented
        return self.name < other.name

    def transform_coordinates(self, transformer: Transformer) -> None:
        """Transform all coordinates in this node and its children using the provided Transformer."""
        for prop in self.properties:
            if prop.name == "point" and isinstance(prop.value, list) and len(prop.value) % 3 == 0:
                # transformer = Transformer.from_crs("EPSG:3006", "EPSG:4326", always_xy=True)
                transformed_points = []
                arr = np.array(prop.value).reshape(-1, 3)  # shape (N, 3)
                x_list = arr[:, 0].tolist()
                y_list = arr[:, 1].tolist()
                z_list = arr[:, 2].tolist()
                for x, y, z in zip(x_list, y_list, z_list):
                    x_t, y_t, z_t = transformer.transform(x, y, z)
                    transformed_points.extend(
                        [y_t, z_t, x_t])
                prop.value = transformed_points
        for node in self.nodes:
            node.transform_coordinates(transformer)

    def add_node(self, node: "Node | None") -> None:
        """Add a node to this node."""
        if node is None:
            return
        self.nodes.append(node)

    def add_property(self, prop: Property) -> None:
        """Append a property to this node."""
        self.properties.append(prop)

    def __repr__(self, level=0) -> str:
        """Export a node as string."""
        indent = "\t" * level
        nodestr = "\n".join([n.__repr__(level+1) for n in self.nodes])
        if len(self.properties) == 0:
            ret = f"{indent}{self.name} {{\n{nodestr}{indent}}}\n"
        else:
            propstr = "\n".join([p.__repr__(level+1) for p in self.properties])
            ret = f"{indent}{self.name} {{\n{propstr}\n{nodestr}{indent}}}\n"
        return f"{self.comment}{ret}"

    @staticmethod
    def fromQGisLayer(layer: QgsMapLayer):
        """
        Create OpenInventor from a QGsVectorLayer.

        Uses all geometries from all layers.
        Returns None if
            renderer is invalid
            renderer().paintEffect() isnt a QgsColorEffect
            geometries are invalid
        """
        if isinstance(layer, QgsVectorLayer):
            renderer = layer.renderer()
            if renderer is None:
                return None

            root = Node.fromQGis(*get_vertices(layer),
                                 *get_symbols(renderer)
                                 )
            if root is None:
                return None
            root.add_node(Node.fromQGisAnnotations(get_labels(layer)))
            from_crs = layer.crs()
            to_crs = SWEREF99_GEO
            if from_crs == to_crs:
                return root
            transformer = Transformer.from_crs(
                from_crs.authid(), to_crs.authid(), always_xy=True)

            root.transform_coordinates(transformer)
            return root

    @staticmethod
    def fromQgisAnnotation(annotation: QgsAnnotationPointTextItem,
                           height: float = 100000,
                           sx: float = 10,
                           sy: float = 10,
                           sz: float = 10
                           ) -> 'Node | None':
        """
        Create Node data from a single annotation.

        Args:
            annotation (QgsAnnotationPointTextItem): The annotation to convert.
            height (float, optional): The height at which to place the annotation. Defaults to 100000.
            sx (float, optional): Scale in x direction. Defaults to 10.
            sy (float, optional): Scale in y direction. Defaults to 10.
            sz (float, optional): Scale in z direction. Defaults to 10.

        Returns None if annotation is invalid.

        Note: Annotations are exported using the Open Inventor format.
        url: https://mevislabdownloads.mevis.de/docs/current/////MeVis/ThirdParty/Documentation/Publish/OpenInventorReference
        """
        if annotation.point().isEmpty():
            return None

        text = annotation.text()
        angle = math.radians(annotation.angle())
        font = annotation.format().font()
        size = font.pointSizeF()
        color = annotation.format().color()
        tx = annotation.point().x()
        ty = annotation.point().y()
        tz = height
        segments = text_to_segments(text, font=font, size=size)

        points = []
        coord_index = []
        idx = 0

        for (x1, y1), (x2, y2) in segments:
            points.extend(
                [
                    QgsPoint(
                        x1 * sx * math.cos(angle) - y1 *
                        sy * math.sin(angle) + tx,
                        x1 * sx * math.sin(angle) + y1 *
                        sy * math.cos(angle) + ty,
                        tz
                    ),
                    QgsPoint(
                        x2 * sx * math.cos(angle) - y2 *
                        sy * math.sin(angle) + tx,
                        x2 * sx * math.sin(angle) + y2 *
                        sy * math.cos(angle) + ty,
                        tz
                    )
                ]
            )
            coord_index.extend([idx, idx+1, -1])
            idx += 2

        inventor = Node.fromQGis(
            points, coord_index, color=color, linewidth=2.0)

        return inventor

    @staticmethod
    def fromQGisAnnotations(annotations: list[QgsAnnotationPointTextItem], height: float = 0) -> 'Node | None':
        # pylint: disable=line-too-long
        """
        Create Node data from a list of annotations.

        Returns None if any annotation is invalid.

        Note: Annotations are exported using the Open Inventor format.
        url: https://mevislabdownloads.mevis.de/docs/current/////MeVis/ThirdParty/Documentation/Publish/OpenInventorReference
        """
        if len(annotations) == 0:
            return None

        textNodes = Node("Separator")
        for t in annotations:
            if t.point().isEmpty():
                return None

            textNodes.add_node(Node.fromQgisAnnotation(t, height=height))

        return textNodes

    @staticmethod
    def fromQGis(coords: list[QgsPoint], coord_index: list[int], color: QColor = QColor("red"), linewidth: float = 5.0) -> 'Node | None':
        """
        Create Node data from a geometry collection.

        Arguments:
            coords (list[QgsPoint]): List of coordinates.
            coord_index (list[int]): List of coordinate indices.
            color (QColor, optional): Color of the lines. Defaults to red.
            linewidth (float, optional): Width of the lines. Defaults to 5.0.

        Returns:
            Node | None: The created Node or None if collection is invalid.
        """
        if len(coords) == 0:
            return None
        if len(coord_index) == 0:
            return None
        root = Node("Separator")

        drawstyle = Node("DrawStyle")
        drawstyle.add_property(Property("lineWidth", linewidth))

        colorNode = Node("Material")
        colorNode.add_property(
            Property(
                "emissiveColor",
                [
                    round(color.redF(), 2),
                    round(color.greenF(), 2),
                    round(color.blueF(), 2)
                ]
            )
        )

        root.add_node(drawstyle)
        root.add_node(colorNode)

        coordNode = Node("Coordinate3")
        coordList = []

        for c in coords:
            coordList.extend(
                [
                    c.x(),
                    c.y(),
                    c.z() if c.is3D() else 0,
                ]
            )
        coordNode.add_property(Property("point", coordList))
        root.add_node(coordNode)

        indexLineSet = Node("IndexedLineSet")
        indexLineSet.add_property(Property("coordIndex", coord_index))

        root.add_node(indexLineSet)
        return root

    def toVectorLayers(self) -> list[QgsVectorLayer]:
        """
        Create a list of QgsVectorLayers from a Node.

        Returns a list of QgsVectorLayers.
        """
        line = QgsLineString()
        layers = []
        layer = QgsVectorLayer("LineString", "ImportedLayer", "memory")
        symbol = QgsLineSymbol.createSimple(
            {'color': 'black', 'width': '1'})  # Simple line symbol

        # Create a renderer and set the manually created symbol
        assert symbol is not None
        renderer = QgsSingleSymbolRenderer(symbol)
        layer.setRenderer(renderer)
        lineWidth = 2.0
        color = QColor("red")

        def isTopLevelNode(node: Node) -> bool:
            return len([node.name for node in self.nodes if node.name == "Separator"]) > 0

        if self.name == "Separator":
            if not isTopLevelNode(self):
                layers.append(layer)

        for n in self.nodes:
            if n.name == "Separator":
                layers.extend(n.toVectorLayers())
            else:
                for p in n.properties:
                    if p.name == "point":
                        if isinstance(p.value, list):
                            if len(p.value) % 3 != 0 and len(p.value) != 0:
                                continue
                            for index in range(0, len(p.value), 3):
                                line.addVertex(
                                    QgsPoint(p.value[index], p.value[index + 1], p.value[index + 2]))

                    elif p.name == "emissiveColor":
                        color = QColor.fromRgbF(
                            p.value[0], p.value[1], p.value[2])
                    elif p.name == "linewidth":
                        # parsed value is always a list, even if it's a single value
                        lineWidth = float(p.value[0])
                    # elif p.name == "coordIndex":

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

        return layers


class OpenInventor():
    """Used to import and export OpenInventor data."""

    def __init__(self, node: Node | None = None):
        """Create an OpenInventor object using an optional root node."""
        self.root = node

    def __eq__(self, other: object) -> bool:
        """
        Check if two OpenInventor objects are equal.

        Returns False if the objects are different.
        """
        if not isinstance(other, OpenInventor):
            return NotImplemented
        return self.root == other.root

    def set_root(self, node: Node | None):
        """Set root node. Over-writes current unconditionally."""
        self.root = node

    def toVectorLayers(self) -> list[QgsVectorLayer]:
        """
        Generate QgsVectorLayers from nodes.

        Returns a list of QgsVectorLayers.
        """
        assert self.root is not None
        return self.root.toVectorLayers()

    @staticmethod
    def fromString(input_str: str):
        """Create an OpenInventor from a string."""
        lexer.input(input_str)
        res = parser.parse(input_str)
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
    def fromQGisLayers(layers: Sequence[QgsMapLayer]):
        """
        Create OpenInventor from a Sequence of QgsMapLayers.

        Will only use vector layers.
        Returns None if no vector layers are found.
        """

        def add_meta_data(n: Node | None, layer: QgsMapLayer):
            """Add metadata to the node from the layer."""
            if n is None:
                return
            project = layer.project()
            if project is not None:
                creation_date = project.metadata(
                ).creationDateTime().toString("dd-MMM-yyyy")
            else:
                creation_date = date.today().strftime("%d-%b-%Y")
            latest_change = date.today().strftime("%d-%b-%Y")
            n.comment = f"""#Inventor V2.1 ascii
            #type:Mission
#name:{layer.name()}
#design date: {creation_date}
#date of latest change: {latest_change}
"""
        layertypes = [QgsMapLayerType.VectorLayer]
        vector_layers = [
            layer for layer in layers if layer.type() in layertypes]
        root = Node("Separator")
        oi = OpenInventor(root)
        if len(vector_layers) == 1:
            oi.set_root(Node.fromQGisLayer(vector_layers[0]))
        else:
            for layer in layers:
                if layer.type() in layertypes:
                    n = Node.fromQGisLayer(layer)
                    if n is not None:
                        root.add_node(n)
        add_meta_data(root, vector_layers[0])
        assert oi.root is not None
        return oi

    def __repr__(self) -> str:
        """Export data as string."""
        return f"{str(self.root)}"

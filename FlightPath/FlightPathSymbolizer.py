from dataclasses import dataclass
from enum import IntEnum

from qgis.PyQt.QtCore import Qt, QVariant
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    QgsSimpleLineSymbolLayer,
    QgsSymbol,
    QgsRendererCategory,
    QgsCategorizedSymbolRenderer,
    QgsVectorLayer,
    QgsField,
    QgsFields,
    QgsFeature,
    QgsGeometry
)

class TrackType(IntEnum):
    """
    An enumeration representing the different types of tracks.
    """
    FOX = 0

@dataclass(frozen=True)
class GeometrySymbol:
    """
    A class representing a geometry symbol.
    """
    color: QColor
    width: float
    style: Qt.PenStyle = Qt.PenStyle.SolidLine

class TrackInfo:
    """
    A class representing track information.
    """
    def __init__(self, ttype: TrackType):
        color = QColor('blue') if ttype == TrackType.FOX else QColor('red')
        self.main: GeometrySymbol = GeometrySymbol(color, 1.5)
        self.t0: GeometrySymbol = GeometrySymbol(color, 1)
        self.addon: GeometrySymbol = GeometrySymbol(color, 0.5, Qt.PenStyle.DashLine)
        self.time_marker: GeometrySymbol = GeometrySymbol(QColor(100, 100, 100), 1)

class FlightPathSymbolizer:
    """
    A class representing a renderer for a flight path.
    """
    LINE_TYPE = "line_type"
    CATEGORY_MAIN = "main"
    CATEGORY_T0 = "t0"
    CATEGORY_ADDON = "addon"
    CATEGORY_TIME_MARKER = "time_marker"
    def __init__(self, layer: QgsVectorLayer, ttype: TrackType = TrackType.FOX):
        """
        Creates a renderer for the given layer.
        """
        # ----- Symbol Definitions -----
        # Main Centerline
        info = TrackInfo(ttype)
        self.layer = layer
        main_line_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        assert isinstance(main_line_symbol, QgsSymbol)
        main_line_layer = QgsSimpleLineSymbolLayer(info.main.color, info.main.width, info.main.style)  # Thicker
        main_line_symbol.changeSymbolLayer(0, main_line_layer)

        # T0 Marker
        t0_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        assert isinstance(t0_symbol, QgsSymbol)
        t0_layer = QgsSimpleLineSymbolLayer(info.t0.color, info.t0.width, info.t0.style)  # Thicker
        t0_symbol.changeSymbolLayer(0, t0_layer)

        # Addon Lines
        addon_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        assert isinstance(addon_symbol, QgsSymbol)
        addon_line_layer = QgsSimpleLineSymbolLayer(info.addon.color, info.addon.width, info.addon.style)  # Thinner
        addon_symbol.changeSymbolLayer(0, addon_line_layer)

        # Time marker lines
        marker_line_symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        assert isinstance(marker_line_symbol, QgsSymbol)
        marker_line_layer = QgsSimpleLineSymbolLayer(info.time_marker.color, info.time_marker.width, info.time_marker.style)  # White lines
        marker_line_symbol.changeSymbolLayer(0, marker_line_layer)

        # ----- Categorized Renderer -----
        categories = [
            QgsRendererCategory(self.CATEGORY_MAIN, main_line_symbol, 'Main Centerline'),
            QgsRendererCategory(self.CATEGORY_T0, t0_symbol, 't0 marker'),
            QgsRendererCategory(self.CATEGORY_ADDON, addon_symbol, 'addons Line'),
            QgsRendererCategory(self.CATEGORY_TIME_MARKER, marker_line_symbol, 'Markers Line')
        ]

        self.renderer = QgsCategorizedSymbolRenderer(self.LINE_TYPE, categories)

    def set_features(self, geometries: list[QgsGeometry]) -> None:
        """
        Set the features for the renderer.
        """
        provider = self.layer.dataProvider()
        assert provider is not None, "Layer has no data provider"
        # provider.addFeatures(features)
        provider.truncate()
        field_names = [field.name() for field in self.layer.fields()]
        if self.LINE_TYPE not in field_names:
            # Add a new text field for line type
            new_field = QgsField(self.LINE_TYPE, QVariant.String)
            provider.addAttributes([new_field])
            self.layer.updateFields()
        features = []
        for i, geom in enumerate(geometries):
            fields = QgsFields()
            fields.append(QgsField(self.LINE_TYPE, QVariant.String))
            feature = QgsFeature(fields)
            feature.setGeometry(geom)
            match i:
                case 0:
                    line_type = self.CATEGORY_MAIN
                case 1:
                    line_type = self.CATEGORY_T0
                case 2:
                    line_type = self.CATEGORY_ADDON
                case 3:
                    line_type = self.CATEGORY_TIME_MARKER
                case _:
                    line_type = 'other'

            # Update the attribute
            feature[0] = line_type
            features.append(feature)
            self.layer.updateFeature(feature)
        provider.addFeatures(features)

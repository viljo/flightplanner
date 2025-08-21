from dataclasses import dataclass
from enum import StrEnum

from qgis.PyQt.QtCore import Qt, QVariant
from qgis.PyQt.QtGui import QColor, QFont
from qgis.core import (
    QgsSimpleLineSymbolLayer,
    QgsSymbol,
    QgsRendererCategory,
    QgsCategorizedSymbolRenderer,
    QgsVectorLayer,
    QgsField,
    QgsFields,
    QgsFeature,
    QgsProperty,
    QgsWkbTypes,
    QgsPalLayerSettings,
    QgsTextFormat,
    QgsRuleBasedLabeling,
    QgsPropertyCollection,
)


class TrackType(StrEnum):
    """
    An enumeration representing the different types of tracks.
    """
    TARGET = "Target"
    INTERCEPTOR = "Interceptor"
    DRONER = "Droner"
    TOWED_TARGET = "Towed Target"
    MISSILE = "Missile"
    OTHER = "Other"

    def color(self) -> QColor:
        match self:
            case self.TARGET:
                return QColor("blue")
            case self.INTERCEPTOR:
                return QColor("red")
            case self.DRONER:
                return QColor("cyan")
            case self.TOWED_TARGET:
                return QColor("orange")
            case self.MISSILE:
                return QColor("lightgreen")
            case self.OTHER:
                return QColor("magenta")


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
    BASE_COLOR = QColor("white")

    def __init__(self, ttype: TrackType):
        color = ttype.color()
        self.main: GeometrySymbol = GeometrySymbol(self.BASE_COLOR, 1)
        self.t0: GeometrySymbol = GeometrySymbol(color, 1)
        self.addon: GeometrySymbol = GeometrySymbol(
            self.BASE_COLOR, 0.75, Qt.PenStyle.DashLine)
        self.major_time_marker: GeometrySymbol = GeometrySymbol(
            color, 1)
        self.minor_time_marker: GeometrySymbol = GeometrySymbol(
            color, 0.75)


class TrackSymbolizer:
    """
    A class representing a renderer for a flight path.
    """
    FEATURE_TYPE = "feature_type"
    CATEGORY_MAIN = "main"
    CATEGORY_T0 = "t0"
    CATEGORY_ADDON = "addon"
    CATEGORY_MAJOR_TIME_MARKER = "major_time_marker"
    CATEGORY_MINOR_TIME_MARKER = "minor_time_marker"

    TIMESTAMP_FIELD = "timestamp"

    LABEL_LAYER_NAME = "labels"
    MINOR_SCALE_LIMIT = 40000
    MAJOR_SCALE_LIMIT = 100000
    ADDON_SCALE_LIMIT = 60000

    def __init__(self, ttype: TrackType = TrackType.TARGET):
        """
        Creates a renderer for the given layer.
        """
        info = TrackInfo(ttype)
        main_line_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.LineGeometry)
        self.font_color = info.major_time_marker.color
        assert isinstance(main_line_symbol, QgsSymbol)
        main_line_layer = QgsSimpleLineSymbolLayer(
            info.main.color,
            info.main.width,
            info.main.style
        )
        main_line_symbol.changeSymbolLayer(0, main_line_layer)

        # T0 Marker
        t0_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.LineGeometry)
        assert isinstance(t0_symbol, QgsSymbol)
        t0_layer = QgsSimpleLineSymbolLayer(
            info.t0.color,
            info.t0.width,
            info.t0.style
        )
        t0_symbol.changeSymbolLayer(0, t0_layer)

        # Addon Lines
        addon_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.LineGeometry)
        assert isinstance(addon_symbol, QgsSymbol)
        addon_line_layer = QgsSimpleLineSymbolLayer(
            info.addon.color,
            info.addon.width,
            info.addon.style
        )
        addon_scale_expression = f"CASE WHEN @map_scale > {self.ADDON_SCALE_LIMIT} THEN 0 ELSE 100 END"
        addon_symbol.setDataDefinedProperty(
            QgsSymbol.PropertyOpacity,
            QgsProperty.fromExpression(addon_scale_expression)
        )
        addon_symbol.changeSymbolLayer(0, addon_line_layer)

        # Major time marker lines
        major_marker_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.LineGeometry)
        assert isinstance(major_marker_symbol, QgsSymbol)
        major_marker_line_layer = QgsSimpleLineSymbolLayer(
            info.major_time_marker.color,
            info.major_time_marker.width,
            info.major_time_marker.style
        )
        major_marker_symbol.changeSymbolLayer(0, major_marker_line_layer)

        # Minor time marker lines
        minor_marker_symbol = QgsSymbol.defaultSymbol(QgsWkbTypes.LineGeometry)
        assert isinstance(minor_marker_symbol, QgsSymbol)
        minor_marker_layer = QgsSimpleLineSymbolLayer(
            info.minor_time_marker.color,
            info.minor_time_marker.width,
            info.minor_time_marker.style
        )

        minor_scale_expression = f"CASE WHEN @map_scale > {self.MINOR_SCALE_LIMIT} THEN 0 ELSE 100 END"
        minor_marker_symbol.setDataDefinedProperty(
            QgsSymbol.PropertyOpacity,
            QgsProperty.fromExpression(minor_scale_expression)
        )
        minor_marker_symbol.changeSymbolLayer(0, minor_marker_layer)

        # ----- Categorized Renderer -----
        categories = [
            QgsRendererCategory(self.CATEGORY_MAIN,
                                main_line_symbol, 'main track'),
            QgsRendererCategory(self.CATEGORY_T0, t0_symbol, 't0'),
            QgsRendererCategory(self.CATEGORY_ADDON, addon_symbol, 'addons'),
            QgsRendererCategory(self.CATEGORY_MAJOR_TIME_MARKER,
                                major_marker_symbol, 'major markers'),
            QgsRendererCategory(self.CATEGORY_MINOR_TIME_MARKER,
                                minor_marker_symbol, 'minor markers'),
        ]
        self.renderer = QgsCategorizedSymbolRenderer(
            self.FEATURE_TYPE, categories)

    def symbolize_layer(self, track_layer: QgsVectorLayer, features: list[QgsFeature]) -> None:
        """Adds symbolization and labels to the given layer.

        Args:
            track_layer(QgsVectorLayer): The layer to symbolize.
            features(list[QgsFeature]): The features to symbolize.
        """

        track_layer.startEditing()
        provider = track_layer.dataProvider()
        assert provider is not None, "Layer has no data provider"
        provider.truncate()
        fields = QgsFields()
        fields.append(QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        fields.append(
            QgsField(TrackSymbolizer.TIMESTAMP_FIELD, QVariant.Double))
        provider.addAttributes(fields)
        provider.addFeatures(features)
        track_layer.updateFields()

        if not track_layer.labelsEnabled():
            text_format = QgsTextFormat()
            text_format.setFont(QFont("Arial", 18, QFont.Bold))
            text_format.setColor(self.font_color)
            label_settings = QgsPalLayerSettings()
            label_settings.setFormat(text_format)
            label_settings.fieldName = TrackSymbolizer.TIMESTAMP_FIELD
            label_settings.enabled = True
            label_settings.placement = QgsPalLayerSettings.Line
            label_settings.drawLabels = True
            props = QgsPropertyCollection()

            props.setProperty(QgsPalLayerSettings.PositionX,
                              QgsProperty.fromExpression(
                                  "x(start_point($geometry))")
                              )
            props.setProperty(QgsPalLayerSettings.PositionY,
                              QgsProperty.fromExpression(
                                  "y(start_point($geometry))")
                              )
            label_settings.setDataDefinedProperties(props)

            root_rule = QgsRuleBasedLabeling.Rule(None)

            # Create child rules with their own settings
            major_settings = QgsPalLayerSettings(label_settings)
            minor_settings = QgsPalLayerSettings(label_settings)

            major_rule = QgsRuleBasedLabeling.Rule(major_settings)
            major_rule.setFilterExpression(
                f"feature_type = '{TrackSymbolizer.CATEGORY_MAJOR_TIME_MARKER}'")
            major_rule.setMinimumScale(self.MAJOR_SCALE_LIMIT)

            minor_rule = QgsRuleBasedLabeling.Rule(minor_settings)
            minor_rule.setFilterExpression(
                f"feature_type = '{TrackSymbolizer.CATEGORY_MINOR_TIME_MARKER}'")
            minor_rule.setMinimumScale(self.MINOR_SCALE_LIMIT)

            root_rule.appendChild(major_rule)
            root_rule.appendChild(minor_rule)

            rules = QgsRuleBasedLabeling(root_rule)
            track_layer.setLabeling(rules)
            track_layer.setLabelsEnabled(True)
            track_layer.setRenderer(self.renderer)
        track_layer.commitChanges()

from dataclasses import dataclass, field
from enum import Flag, auto
import json
import math

import numpy as np
from Units import Rotation, Velocity
from Units.Distance import Distance
from qgis.core import QgsPoint
from FlightPath.curve_calculations import rotationMatrix, get_course_difference_angle
from FlightPath.Widgets.Components.CourseDifferenceInput import AngleType, CourseDifference


@dataclass
class FlightRelation:
    """
    A class that represents a relation between two layers.
    """
    class Type(Flag):
        BY_DISTANCE = auto()
        BY_TIME = auto()
        BY_SPEED = auto()
        BY_SIDE_ANGLE = auto()
        BY_DELTA_HEIGHT = auto()
        BY_COURSE_DIFFERENCE = auto()

    id: str
    value: dict[Type, QgsPoint | float | int |
                Velocity | Distance | CourseDifference] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.delta_height().as_meters() > self.distance().as_meters():
            raise ValueError(
                "Height difference cannot be larger than the total distance")

    def translation_vector(self) -> np.ndarray:
        """Get the delta position vector based on 3D distance, delta height, and side angle."""
        distance_3d = self.distance().as_meters()
        delta_h = self.delta_height().as_meters()
        sa = self.side_angle()%360
        sa = -np.radians(sa)
        distance_2d = np.sqrt(distance_3d**2 - delta_h**2)
        return np.array(
            [
                [distance_2d*np.cos(sa)],
                [distance_2d*np.sin(sa)],
                [delta_h],
            ]
        )

    def __value(self, key: Type, default):
        if key in self.value:
            return self.value[key]
        return default

    def velocity(self) -> Velocity:
        """Get the velocity of the relation."""
        return self.__value(self.Type.BY_SPEED, Velocity(0))

    def rotation(self) -> np.ndarray:
        """Get the rotation of the relation.

           I.e the rotation matrix
        """
        course_difference: CourseDifference | None = self.__value(
            self.Type.BY_COURSE_DIFFERENCE, None)

        if course_difference is None:
            # No course difference, return identity matrix
            return np.eye(3)

        if course_difference.angle_type == AngleType.ASPECT_ANGLE:
            cd = get_course_difference_angle(side_angle=self.side_angle(), aspect_angle=course_difference.angle)
            R = rotationMatrix(np.radians(cd))
        elif course_difference.angle_type == AngleType.COURSE_DIFFERENCE:
            R = rotationMatrix(np.radians(course_difference.angle))

        return R

    def inclination(self) -> float:
        """Get the inclination of the relation."""
        return 0

    def heading(self) -> float:
        """Get the inclination of the relation."""
        return Rotation.rotation_around_z_degrees(self.rotation())

    def distance(self) -> Distance:
        """Get the distance in 3D of the relation."""
        return self.__value(self.Type.BY_DISTANCE, Distance(0))

    def delta_height(self) -> Distance:
        """Get the delta height of the relation."""
        return self.__value(self.Type.BY_DELTA_HEIGHT, Distance(0))

    def time(self) -> int:
        """Get the time of the relation."""
        return self.__value(self.Type.BY_TIME, 0)

    def side_angle(self) -> float:
        """Get the side angle of the relation."""
        return self.__value(self.Type.BY_SIDE_ANGLE, 0.0)

    def course_difference(self) -> float:
        """Get the course difference of the relation."""
        return self.__value(self.Type.BY_COURSE_DIFFERENCE, None)

    def __str__(self) -> str:
        """Get the string representation of the relation."""
        return f"Relation: {self.id}"

    def __eq__(self, other: object) -> bool:
        """Check if the relation is equal to another object."""
        if other is None:
            return False
        if isinstance(other, FlightRelation):
            return (
                self.id == other.id and
                self.velocity() == other.velocity() and
                np.allclose(
                    self.rotation(),
                    other.rotation()
                ) and
                self.time() == other.time() and
                np.allclose(
                    self.translation_vector(),
                    other.translation_vector()
                )
            )
        if isinstance(other, str):
            return self.id == other
        raise TypeError(
            f"Cannot compare {type(other)} to FlightRelation")

    def __ne__(self, value: object) -> bool:
        return not self.__eq__(value)

    @staticmethod
    def from_json(json_data: str) -> "FlightRelation":
        """Create a FlightRelation from a JSON string."""
        return FlightRelation.from_dict(json.loads(json_data))

    @staticmethod
    def from_dict(json_data: dict) -> "FlightRelation":
        """Create a FlightRelation from a JSON dictionary."""

        def _from_dict(type_key: int, value_data):
            """Convert dictionary data back to appropriate objects."""
            relation_type = FlightRelation.Type(type_key)

            if relation_type == FlightRelation.Type.BY_SPEED:
                return Velocity.from_dict(value_data)
            elif relation_type in [FlightRelation.Type.BY_DISTANCE, FlightRelation.Type.BY_DELTA_HEIGHT]:
                return Distance.from_dict(value_data)
            elif relation_type == FlightRelation.Type.BY_COURSE_DIFFERENCE:
                return CourseDifference.from_dict(value_data)
            elif relation_type == FlightRelation.Type.BY_TIME:
                return int(value_data)
            elif relation_type == FlightRelation.Type.BY_SIDE_ANGLE:
                return float(value_data)
            else:
                return value_data

        # Reconstruct the value dictionary
        value_dict = {}
        for type_key_str, value_data in json_data["value"].items():
            type_key = int(type_key_str)  # Convert string key back to int
            relation_type = FlightRelation.Type(type_key)
            value_dict[relation_type] = _from_dict(type_key, value_data)

        return FlightRelation(
            json_data["id"],
            value_dict
        )

    def to_dict(self) -> dict:
        """Convert the FlightRelation to a JSON dictionary."""
        def _to_dict(value):
            if isinstance(value, (Velocity, Distance, CourseDifference)):
                return value.to_dict()
            elif isinstance(value, np.ndarray):
                return value.tolist()
            else:
                return value

        # Convert the value dictionary
        value_dict = {}
        for relation_type, value in self.value.items():
            # Use the enum value as key (will be serialized as int)
            value_dict[relation_type.value] = _to_dict(value)

        return {
            "id": self.id,
            "value": value_dict
        }

    def to_json(self) -> str:
        """Convert the FlightRelation to a JSON string."""
        return json.dumps(self.to_dict())

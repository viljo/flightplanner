from Units.UnitBase import DisplayEnum, UnitConvertible


class Distance(UnitConvertible):
    """
    A class for measuring distances.
    """
    M_PER_FT = 0.3048
    M_PER_MI = 1609.344
    FT_PER_MI = 5280

    class Unit(DisplayEnum):
        """
        The type of distance input.
        """
        M = "m"
        FT = "ft"
        MI = "mi"

    # convert any unit to meters (base unit)
    _to_base = {
        Unit.M: lambda v, ctx: v,
        Unit.FT: lambda v, ctx: v * Distance.M_PER_FT,
        Unit.MI: lambda v, ctx: v * Distance.M_PER_MI,
    }

    # convert meters (base unit) to target unit
    _from_base = {
        Unit.M: lambda v, ctx: v,
        Unit.FT: lambda v, ctx: v / Distance.M_PER_FT,
        Unit.MI: lambda v, ctx: v / Distance.M_PER_MI,
    }

    def as_unit(self, distance_unit: Unit):
        """
        Converts distance to different unit.
        Args:
            distance_instance: Instance of the Distance class.
            new_distance_unit: New unit for distance.
        Returns:
            Distance
        """
        match distance_unit:
            case Distance.Unit.FT:
                return self.as_feet()
            case Distance.Unit.M:
                return self.as_meters()
            case Distance.Unit.MI:
                return self.as_miles()

    def as_feet(self) -> float:
        """
        Convert the distance to feet.
        """
        return self.to(Distance.Unit.FT).value

    def as_meters(self) -> float:
        """
        Convert the distance to meters.
        """
        return self.to(Distance.Unit.M).value

    def as_miles(self) -> float:
        """
        Convert the distance to miles.
        """
        return self.to(Distance.Unit.MI).value

from qgis.core import QgsPoint

def LocalSweref(x: float, y: float, z:float, x_origo:float, y_origo:float) -> tuple[float,float,float]:
    """
    Calculate an offset coordinate, using x,y,z and x,y offset.
    To be used during OpenInventor export
    Returns a tuple of x,y,z.
    """
    return (x,z,y)

def QgsPointAsLocalSweref(point: QgsPoint, x_origo:float, y_origo:float) -> tuple[float,float,float]:
    """
    Caclulate local sweref, based on a QgsPoint and and offset.
    
    Returns the offset coordinates as a tuple
    """
    return LocalSweref(point.x(), point.y(), point.z(), x_origo, y_origo)

def LocalSwerefToQgsPoint(x: float, y:float, z: float, x_origo: float, y_origo: float) -> QgsPoint:
    return QgsPoint(LocalSweref(x, y, z, x_origo, y_origo))
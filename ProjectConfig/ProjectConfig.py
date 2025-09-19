import numpy as np
import json
from qgis.core import QgsProject

class ProjectConfig:
    """
    Works like this:

        pc = ProjectConfig.instance()

        wind_data = pc.read_wind_data()
        pc.save_wind_data(wind_data)
    """
    _instance = None

    @classmethod
    def instance(cls, wind_data=np.nan, wind_units = np.nan):
        if cls._instance is None:  # Check if an instance already exists
            cls._instance = cls(wind_data, wind_units)
        return cls._instance  # Return the single instance
    
    def __init__(self, wind_data = np.nan, wind_units = np.nan):
        if not hasattr(self, "initialized"):
            self.wind_data = wind_data
            self.wind_units = wind_units
            self.initialized = True

    def save_wind_data(self, wind_data: np.array):
        """
        Saves wind data in singleton.
        Args:
            wind_data (np.array): Wind data from the WindCorrDialog table widget.
        """
        self.wind_data = wind_data

    def save_wind_units(self, wind_units: dict):
        """
        Saves wind units in singleton
        Args:
            wind_units (dict): A dictionary with the units in a string
        """
        self.wind_units = wind_units
        wind_units_json_str = json.dumps(wind_units, indent=4)
        project = QgsProject.instance()
        project.writeEntry("WindCorrection", "wind_units", wind_units_json_str)

    def read_wind_data(self):
        """
        Read the saved wind data.
        Return:
            data_exists (bool): Bool indicating if data exists or not.
            wind_data (np.array): Wind data in the same form as in the WindCorrDialog table widget.
        """
        if np.isnan(self.wind_data).any():
            return False, self.wind_data
        else:
            return True, self.wind_data
        
    def read_wind_units(self):
        """
        Read the saved wind data units.
        Return:
            units_exists (bool): Bool indicating if units exists or not.
            wind_units (dict): Dict containing the units.
        """
        if isinstance(self.wind_units, dict):
            return True, self.wind_units
        elif isinstance(self.wind_units, (int, float)) and np.isnan(self.wind_units):
            return True, self.wind_units
        else:
            return False, self.wind_units
        
    def load_wind_data(self):
        """
        Loads both wind data and its units.
        Return:
            data_exists (bool): Bool indicating if data exists or not.
            data (np.array): Wind data in the same form as in the WindCorrDialog table widget.
            units_exists (bool): Bool indicating if units exists or not.
            units (dict): Dict containing the units.
        """
        data_exists, data = self.read_wind_data()
        units_exists, units = self.read_wind_units()
        return data_exists, data, units_exists, units

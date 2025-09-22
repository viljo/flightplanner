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
            project = QgsProject.instance()
            data_exists, data_json_str = project.readEntry("WindCorrection", "wind_data")
            units_exists, units_json_str = project.readEntry("WindCorrection", "wind_units")
            if not data_exists:
                self.wind_data = wind_data
                self.wind_units = wind_units
                self.initialized = True
            else:
                data = json.loads(data_json_str)
                units = json.loads(units_json_str)
                data_arr = np.array([list(sub_dict.values()) for sub_dict in data.values()])
                self.wind_data = data_arr
                self.wind_units = units

    def save_wind_data(self, wind_data: np.array):
        """
        Saves wind data in singleton.
        Args:
            wind_data (np.array): Wind data from the WindCorrDialog table widget.
        """
        self.wind_data = wind_data
        wind_data_dict = self._wind_data_array_to_dict()
        self._dict_to_qgsproject("WindCorrection", "wind_data", wind_data_dict)

    def save_wind_units(self, wind_units: dict):
        """
        Saves wind units in singleton
        Args:
            wind_units (dict): A dictionary with the units in a string
        """
        self.wind_units = wind_units
        self._dict_to_qgsproject("WindCorrection", "wind_units", wind_units)

    def _dict_to_qgsproject(self, scope: str, key: str, dict: dict):
        dict_json_str = json.dumps(dict, indent=4)
        project = QgsProject.instance()
        project.writeEntry(scope, key, dict_json_str)

    def _wind_data_array_to_dict(self):
        data_dict = {}
        rows = len(self.wind_data[:,0])
        columns = len(self.wind_data[0,:])

        for row in range(rows):
            data_dict[str(row)] = {}
            for column in range(columns):
                data_dict[str(row)][str(column)] = self.wind_data[row, column]

        return data_dict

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

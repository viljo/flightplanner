import numpy as np

class ProjectConfig:
    """
    Works like this:

        pc = ProjectConfig.instance()

        wind_data = pc.read_wind_data()
        pc.save_wind_data(wind_data)
    """
    _instance = None

    @classmethod
    def instance(cls, wind_data=np.nan):
        if cls._instance is None:  # Check if an instance already exists
            cls._instance = cls(wind_data)
        return cls._instance  # Return the single instance
    
    def __init__(self, wind_data = np.nan):
        if not hasattr(self, "initialized"):
            self.wind_data = wind_data
            self.initialized = True

    def save_wind_data(self, wind_data: np.array):
        """
        Saves wind data in singleton.
        Args:
            wind_data (np.array): Wind data from the WindCorrDialog table widget.
        """
        self.wind_data = wind_data

    def read_wind_data(self):
        """
        Read the saved wind data.
        Return:
            self.wind_data (np.array): Wind data in the same form as in the WindCorrDialog table widget.
        """
        if np.isnan(self.wind_data).any():
            return False, self.wind_data
        else:
            return True, self.wind_data
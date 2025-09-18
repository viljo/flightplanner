import numpy as np

class ProjectConfig:
    """
    Have not tested but should work by just doing:

        pc = ProjectConfig.instance()

        wind_data = pc.read_wind_data()
        pc.save_wind_data(wind_data)
    """
    _instance = None
    
    def __init__(self):
        if not hasattr(self, "initialized"):
            self.wind_data = None
            self.initialized = True
    
    def instance(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ProjectConfig, cls).__new__(cls)  # Create the instance once
        return cls._instance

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
        return self.wind_data
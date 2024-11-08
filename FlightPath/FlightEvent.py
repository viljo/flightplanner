import numpy as np
#from qgis.core import QgsCurve, QgsLineString, QgsFeature, QgsVectorLayer, QgsPoint, QgsPointXY, QgsProject, QgsTextAnnotation, QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsSymbol
import matplotlib.pyplot as plt


class FlightEvent:

    def __init__(self, start_time, end_time, dt, R, generator, theta = None):
        # Time and step settings
        self.start_time = start_time
        self.end_time = end_time
        self.dt = dt
        self.N = int((end_time-start_time)/dt)
        # Generator can set a action for the flight path
        #   ex: straight flight, curve by banking angle, velocity change
        self.generator = generator       #Generator function returning x, R
        self.v = np.zeros((3,1))         #Velocity
        self.v[0,0] = 100
        self.theta = theta               #Banking angle
        self.R = R                       #Rotation matrix
        self.initial_position = np.zeros((3,1))
        self.isActive = True            #State of FE
        
    def set_initial_position(self, x):
        assert x.shape == (3,1)
        self.initial_position = x

    def render_function(self):
        return self.generator(self)


def rotationMatixAroundZaxis(theta):
    R = np.array([[np.cos(theta), -np.sin(theta), 0],
                 [np.sin(theta), np.cos(theta), 0],
                 [0            , 0            , 1]])
    return R



class FlightPath():
    """
        initial_position    initial position of path x[1,3]

    """
    def __init__(self, initial_position, angle, start_time, end_time):
        self.start_time = start_time
        self.end_time = end_time
        self.initial_position = initial_position
        self.R = rotationMatixAroundZaxis(angle)
        self.flight_events: list[FlightEvent] = []


    
    def render(self): #, layer):
        """Render function: Renders FlightPath (in future by adding QgisCurve to a QgisVectorLayer)

            Is responsible for updating of rotation matrices in each FlightEvent
        """
        position_and_rotations = []
        #Set initial position and rotation
        previous_event_last_position = self.initial_position
        previous_event_rotation = self.R

        for event in self.flight_events:
            if event.isActive:
                #Set 
                event.set_initial_position(previous_event_last_position)
                event.R = previous_event_rotation
                x, R = event.render_function()
                previous_event_rotation = R
                previous_event_last_position = x[:,-1].reshape((3,1))
                #Make list
                position_and_rotations.append((x,R))

        return position_and_rotations

        
    def plot(self):
        """Runs render and plots the result with pyplot"""
        position_and_rotations = self.render()
        ax = plt.figure().add_subplot(projection='3d')
        ax.scatter(0,0,0)
        i = 0 
        for (x, R) in position_and_rotations:
            ax.plot(x[0,:], x[1,:], x[2,:],label='%s data' % i)
            ax.legend(['turn %s' %i, ])
            i = i + 1

        plt.legend()

        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')

        plt.show()


    
    def addFlightEvent(self, new_event: FlightEvent):
        """
        Adds FlightEvent to FlightPath

        Is not responsible for updating rotation matices of FlightEvents (that is done by render())
        Note: A flight event can only be added inside another FlightEvent and within
                the FlightPath itself
        """
        #Assert that new FlightEvent is within FlighPath time bounds
        assert new_event.start_time >= self.start_time
        assert new_event.end_time <= self.end_time

        # First FlightEvent to be added to FlightPath
        if len(self.flight_events) == 0:
            self.flight_events.append(new_event)
            return

        new_flight_events = []
        for event in self.flight_events:
            if event.isActive:
                # Not reached event to place new event into
                if new_event.start_time > event.end_time:
                    new_flight_events.append(event)
                    continue
                # New event is inside of current event
                elif new_event.start_time >= event.start_time and new_event.end_time <= event.end_time:
                    # New event is inside of events time domain
                    if new_event.start_time > event.start_time and new_event.end_time < event.end_time:
                        new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.dt, event.R, event.generator))
                        new_flight_events.append(new_event)
                        new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.dt, new_event.R, event.generator))
                    # New event replaces exiting event
                    elif new_event.start_time == event.start_time and new_event.end_time == event.end_time:
                        new_flight_events.append(new_event)
                    # New event modifies begining of event
                    elif new_event.start_time == event.start_time:
                        new_flight_events.append(new_event)
                        new_flight_events.append(FlightEvent(new_event.end_time, event.end_time, event.dt, new_event.R, event.generator))
                    # New event modifies end of event
                    elif new_event.end_time == event.end_time:
                        new_flight_events.append(FlightEvent(event.start_time, new_event.start_time, event.dt, event.R, event.generator))
                        new_flight_events.append(new_event)
                
                # Passed event to place new event into
                elif new_event.start_time < event.end_time:
                    new_flight_events.append(event)
                    continue
        self.flight_events = new_flight_events
    


    def changeDuration(self, new_end_time):
        """ Changes the duration of the flight path by changing the duration of the last event"""
        self.end_time = new_end_time
        FE = self.flight_events.index[-1]
        #INTE KLAER



#PREDEFINED RENDER FUNCTIONS

def straight_flight_function(FE: FlightEvent):
    assert FE.theta == None, "Theta cannot be nonzero for straight flight"
    x = np.zeros((3,FE.N))
    x[:,0] = FE.initial_position.reshape((3,))
    for i in range(0,FE.N-1):
        x[:,i+1] = x[:,i] + (FE.R@(np.multiply(FE.v,FE.dt))).reshape((3,))
    R = FE.R #Rotation stays the same for straight flight
    return x, R 

def banking_angle_flight(FE: FlightEvent): 
    assert FE.theta != None, "Theta cannot be 0 for banking angle flight"   
    g = 9.81                                    #Gravity constant
    r = FE.v[0,0]**2/(g*np.tan(abs(FE.theta)))  #Turning radius caused by turn
    omega = g*np.tan(abs(FE.theta))/FE.v[0,0]   #Angular velocity
    delta_phi = omega*(FE.end_time-FE.start_time)       #Rotation caused by turn
    x = np.zeros((3,FE.N))
    x[:,0] = FE.initial_position.reshape((3,))
    for i in range(0,FE.N-1):
        deltat = FE.dt*(i+1)
        if (FE.theta > 0): # Right turn
            increment = np.array([[r*np.sin(omega*deltat)],[-r*(1-np.cos(omega*deltat))],[0]])
            increment = FE.R@increment
            x[:,i+1] = x[:,0] + increment.reshape((3,))
            delta_phi = -delta_phi
            
        else: # Left turn
            increment = np.array([[r*np.sin(omega*deltat)],[r*(1-np.cos(omega*deltat))],[0]]).reshape((3,))
            increment = FE.R@increment
            x[:,i+1] = x[:,0] + increment
            delta_phi = delta_phi
        
    #Update rotation matix
    R = FE.R@rotationMatixAroundZaxis(delta_phi)
        
    return x, R



def main():
    flight_path = FlightPath(initial_position= np.zeros((3,1)), angle = np.radians(30) , start_time = -10, end_time = 300)

    flight_path.addFlightEvent(FlightEvent(start_time = -10, end_time = 300, dt = 0.01, R = np.eye(3), generator = straight_flight_function))
    flight_path.addFlightEvent(FlightEvent(start_time = 100, end_time = 300, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta= np.radians(30)))
    flight_path.addFlightEvent(FlightEvent(start_time = 0, end_time = 10, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta= np.radians(30)))
    flight_path.addFlightEvent(FlightEvent(start_time = 20, end_time = 30, dt = 0.01, R = np.eye(3), generator = banking_angle_flight, theta = -np.radians(30)))
    
    

    flight_path.plot()
    

if __name__=="__main__":
    main()

import Base_Objects.Constant as Constant


class Valve:
    def __init__(self, rated_pressure=2.0*10e5, mass=None):
        self.rated_pressure = rated_pressure
        self.pressure_drop = rated_pressure*Constant.Constants.valve_pressure_drop
        if mass == None:
            self.mass = Constant.Constants.valve_mass
        else:
            self.mass = mass


class Check_Valve(Valve):
    def __init__(self,  rated_pressure=2.0*10e5):
        Valve.__init__(self, rated_pressure)


class Burst_Valve(Valve):
    def __init__(self,  rated_pressure=2.0*10e5):
        Valve.__init__(self, rated_pressure,mass=0.01)

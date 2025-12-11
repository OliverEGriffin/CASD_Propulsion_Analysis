from Base_Objects import Propellant
import math
import Base_Objects.Constant as Constant
from Base_Objects import Propellant, Material

class Engine:
    def __init__(self,
                 propellant=Propellant.Propellant("Nitrogen"),
                 thrust=10e-2,
                 expansion_ratio=10e1,
                 inlet_temperature=300,
                 inlet_pressure=10e7
                 ):

        self.thrust = thrust
        self.expansion_ratio = expansion_ratio
        self.inlet_temperature = inlet_temperature
        self.inlet_pressure = inlet_pressure
        self.propellant = propellant

        assert self.thrust > 0
        assert self.expansion_ratio > 1
        assert self.inlet_pressure > 0
        assert self.inlet_temperature > 0

        self.throat_temperature = self.inlet_temperature / find_temperature_ratio_from_mach_number(mach_number=1, specific_heat_ratio=self.propellant.specific_heat_ratio)
        self.throat_pressure = self.inlet_pressure / find_pressure_ratio_from_mach_number(mach_number=1, specific_heat_ratio=self.propellant.specific_heat_ratio)

        assert self.throat_temperature > 0
        assert self.throat_pressure > 0

        self.exit_mach_number = find_mach_number_from_expansion_ratio(expansion_ratio=self.expansion_ratio, specific_heat_ratio=self.propellant.specific_heat_ratio)
        self.exit_temperature = self.inlet_temperature * find_temperature_ratio_from_mach_number(mach_number=self.exit_mach_number, specific_heat_ratio=self.propellant.specific_heat_ratio)

        self.exit_pressure = self.inlet_pressure * find_pressure_ratio_from_mach_number(mach_number=self.exit_mach_number, specific_heat_ratio=self.propellant.specific_heat_ratio)
        self.exit_velocity = find_exit_velocity(
            specific_gas_constant=self.propellant.specific_gas_constant,
            inlet_temperature=self.inlet_temperature,
            inlet_pressure=self.inlet_pressure,
            exit_pressure=self.exit_pressure,
            specific_heat_ratio=self.propellant.specific_heat_ratio
        )

        self.isp = self.exit_velocity * Constant.Constants.engine_efficiency_factor / Constant.Constants.g

        assert self.exit_mach_number > 1
        assert self.exit_temperature > 0
        assert self.exit_pressure > 0
        assert self.exit_velocity > 0

        self.mass_flow_rate = find_mass_flow_rate(
            inlet_pressure=self.inlet_pressure,
            inlet_temperature=self.inlet_temperature,
            desired_thrust=self.thrust,
            exit_velocity=self.exit_velocity,
            exit_pressure=self.exit_pressure,
            expansion_ratio=self.expansion_ratio,
            ambient_pressure=0,
            specific_heat_ratio=self.propellant.specific_heat_ratio)

        assert self.mass_flow_rate > 0

        self.throat_area = find_throat_area(inlet_temperature=self.inlet_temperature,
                                            inlet_pressure=self.inlet_pressure,
                                            mass_flow_rate=self.mass_flow_rate,
                                            specific_heat_ratio=self.propellant.specific_heat_ratio
                                            )

        self.mass = calculate_engine_mass(pressure=inlet_pressure, throat_area=self.throat_area, exit_area=self.throat_area*self.expansion_ratio,inlet_area=self.throat_area*5.0)


def find_expansion_ratio_from_mach_number(mach_number=2.0, specific_heat_ratio=1.4):
    # Equation from https://www.grc.nasa.gov/www/k-12/airplane/rktthsum.html
    return math.pow((1+((specific_heat_ratio-1)/2.0)*math.pow(mach_number, 2.0))*2/(specific_heat_ratio+1), (specific_heat_ratio+1.0)/(2.0*(specific_heat_ratio-1.0)))/mach_number


def find_mach_number_from_expansion_ratio(expansion_ratio=10e2, specific_heat_ratio=1.4, error_margin=10e-3, delta=10e-2):
    # Cannot be found directly so use Newton-Raphson method to converge

    mach_number_guess = 2.0
    for i in range(1, 100):
        function_at_current_value = find_expansion_ratio_from_mach_number(mach_number_guess, specific_heat_ratio) - expansion_ratio
        function_at_current_value_add_delta = find_expansion_ratio_from_mach_number(mach_number_guess+delta, specific_heat_ratio) - expansion_ratio
        derivative_at_current_value = (function_at_current_value_add_delta-function_at_current_value)/delta

        error = function_at_current_value/derivative_at_current_value

        mach_number_guess -= error
        mach_number_guess = max(mach_number_guess, 1.1)
        if abs(error) <= error_margin:
            return mach_number_guess

    else:
        raise Exception("Mach number and Expansion ratio Could not converge")


def find_temperature_ratio_from_mach_number(mach_number=2.0, specific_heat_ratio=1.4):
    return 1.0/(1.0+((specific_heat_ratio-1)/2)*math.pow(mach_number, 2.0))


def find_pressure_ratio_from_mach_number(mach_number=2.0, specific_heat_ratio=1.4):
    return math.pow(find_temperature_ratio_from_mach_number(mach_number=mach_number, specific_heat_ratio=specific_heat_ratio), specific_heat_ratio/(specific_heat_ratio-1.0))


def find_mass_flow_rate(
        inlet_pressure=10e7,
        inlet_temperature=300,
        desired_thrust=10e-2,
        exit_velocity=10e3,
        exit_pressure=10e2,
        expansion_ratio=10e2,
        ambient_pressure=0,
        specific_heat_ratio=1.4):
    return desired_thrust/(
            exit_velocity +
            (expansion_ratio * (ambient_pressure - exit_pressure) * find_throat_area(
                inlet_pressure=inlet_pressure,
                inlet_temperature=inlet_temperature,
                mass_flow_rate=1.0,
                specific_heat_ratio=specific_heat_ratio
                )))


def find_throat_area(inlet_pressure=10e7, inlet_temperature=300.0, mass_flow_rate=10e-2, specific_heat_ratio=1.4):
    return math.pow(1+(specific_heat_ratio-1.0)/2.0, (specific_heat_ratio+1.0)/(2*(specific_heat_ratio-1.0))) * math.sqrt(inlet_temperature*Constant.Constants.R/specific_heat_ratio) * mass_flow_rate / inlet_pressure


def find_exit_velocity(specific_gas_constant=1000, inlet_temperature=300.0, inlet_pressure=10e7, exit_pressure=10e2, specific_heat_ratio=1.4):
    return math.sqrt(
        (1-math.pow(exit_pressure/inlet_pressure, (specific_heat_ratio-1)/specific_heat_ratio))*2*specific_gas_constant*specific_heat_ratio*inlet_temperature/((specific_heat_ratio-1)))


def calculate_engine_mass(pressure=10e7, throat_area=10e-2, exit_area=10e1, inlet_area=0.01):
    mat = Material.Material("aluminium_6061_t6")
    length = 0.02
    multiplyer = 3
    mean_area = (throat_area+exit_area+inlet_area)/3.0
    mean_diameter = math.sqrt(mean_area*4.0/math.pi)
    t = pressure * mean_diameter / (2.0 * mat.yield_stress)

    volume = t * length * math.pi * mean_diameter * multiplyer

    return volume * mat.density
"""
engine = Engine(
    propellant=Propellant.Propellant("Helium"),
    thrust=1.0,
    expansion_ratio=105.0,
    inlet_temperature=300,
    inlet_pressure=100*10e6
)

print(f"throat t")
print(engine.throat_temperature)
print(engine.inlet_temperature /0.8333)
print(f"exit t")
print(engine.exit_temperature)
print(engine.inlet_temperature * 0.333)
print(f"exit_mach_number = {engine.exit_mach_number}")
print(engine.throat_pressure)
print(engine.exit_pressure)
print(engine.inlet_pressure * 0.02)
print(engine.exit_temperature)

print(engine.isp)
"""
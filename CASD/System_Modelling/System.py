from System_Modelling import Valve, Engine, Tank
from Base_Objects import Propellant, Material
import math
import Base_Objects.Constant as Constant
import json


class System:
    def __init__(self, propellant, tank_material, tank_pressure=10e7,  tank_temperature=300, tank_diameter=0.1, engine_thrust=0.1, expansion_ratio=100, engine_inlet_pressure=5.0*10e6):

        self.bleed_fuel_valve = Valve.Valve(rated_pressure=tank_pressure)
        self.main_fuel_valve = Valve.Valve(rated_pressure=tank_pressure)
        self.check_valve = Valve.Check_Valve(rated_pressure=tank_pressure)
        self.burst_valve = Valve.Burst_Valve(rated_pressure=tank_pressure)

        self.propellant = propellant
        self.tank_material = tank_material

        self.engine = Engine.Engine(
            propellant=self.propellant,
            thrust=engine_thrust,
            expansion_ratio=expansion_ratio,
            inlet_temperature=tank_temperature,
            inlet_pressure=engine_inlet_pressure
        )
        self.un_usable_pressure = self.engine.inlet_pressure + self.main_fuel_valve.pressure_drop + self.check_valve.pressure_drop

        if self.un_usable_pressure > tank_pressure:
            print(f"WARNING un_usable_pressure > tank_pressure       {self.un_usable_pressure/100000}>{tank_pressure/100000}")

        self.tank = Tank.Tank(
            self.propellant,
            tank_material,
            diameter=tank_diameter,
            tank_propellant_pressure=tank_pressure,
            tank_unusable_pressure=self.un_usable_pressure,
            tank_temperature=tank_temperature,
            non_spherical_safety_factor=1.1
        )

        self.non_fuel_or_tank_mass = (
                        self.bleed_fuel_valve.mass
                        + self.main_fuel_valve.mass
                        + self.check_valve.mass
                        + self.engine.mass
                        + Constant.Constants.pressure_transducer_number*Constant.Constants.pressure_transducer_mass
                        ) * Constant.Constants.excess_mass_factor

        self.dry_mass = self.tank.dry_mass \
                        + self.bleed_fuel_valve.mass \
                        + self.main_fuel_valve.mass \
                        + self.check_valve.mass \
                        + self.engine.mass \
                        + Constant.Constants.pressure_transducer_number*Constant.Constants.pressure_transducer_mass

        self.wet_mass = self.tank.wet_mass \


    def delta_v_with_payload(self, payload_mass):
        return self.engine.isp*9.81*math.log((payload_mass+self.wet_mass)/(self.dry_mass+payload_mass), math.e)

    def fuel_used_for_delta_v(self, payload_mass, wet_mass, delta_v):
        fuel_mass = (payload_mass+wet_mass)*(1.0-math.pow(math.e, -delta_v/(self.engine.isp*Constant.Constants.g)))
        assert fuel_mass >= 0
        return fuel_mass

    def run_mission_simulation(self, payload_mass, plot_mission=False):
        mission_burns = Constant.Constants.mission_burns
        simulation_mass = self.wet_mass
        simulation_burn_times = []
        simulation_masses = []

        for i in mission_burns:
            simulation_masses.append(simulation_mass)
            delta_m = self.fuel_used_for_delta_v(payload_mass, simulation_mass, i["delta_v"])
            simulation_burn_times.append(delta_m/self.engine.mass_flow_rate)
            simulation_mass -= delta_m
            simulation_masses.append(simulation_mass)

        if simulation_mass < self.dry_mass:
            raise Exception(f"Simulation Mass {simulation_mass} is bellow dry mass {self.dry_mass}")

        if plot_mission:
            for i in range(len(mission_burns)):
                # Print the burn data to terminal
                print(f"For burn {i}:\n \tDelta V Required null\n \tStarting at time null\n \t Burn time {simulation_burn_times[i]}s")

        return max(simulation_burn_times)

    def dump_json_file(self, file_name="Outputs"):
        data = {
            "Dry Mass (kg)": self.dry_mass,
            "Wet Mass (kg)": self.wet_mass,
            "Unusable Pressure (Bar)": self.un_usable_pressure/100000,
            "Engine": {
                "Thrust (N):": self.engine.thrust,
                "Mass Flow Rate (g/s):": self.engine.mass_flow_rate*1000,
                "Area (mm^2):": self.engine.throat_area*10e6,
                "Isp": self.engine.isp,
                "Feed Pressure (Bar)": self.engine.inlet_pressure/100000,
                "Mass (g)": self.engine.mass * 1000
            },
            "Tank": {
                "Tank Pressure (Bar)": self.tank.tank_propellant_pressure/100000,
                "Tank Inner Diameter (mm)": self.tank.inner_diameter * 1000,
                "Tank Outer Diameter (mm)": self.tank.outer_diameter * 1000,
                "Tank Wall Thickness (mm)": self.tank.thickness * 1000,
                "Tank Unusable Propellant (g)": self.tank.unusable_propellant_mass * 1000,
                "Dry Mass (g)": self.tank.dry_mass * 1000,
                "Wet Mass (g)": self.tank.wet_mass * 1000,
                "Tank Yield Stress (MPa)": self.tank.tank_material.yield_stress / 1000000
            },
            "Main Fuel Valve": {
                "Pressure Drop(Bar)": self.main_fuel_valve.pressure_drop/100000
            },
            "Check Fuel Valve": {
                "Pressure Drop(Bar)": self.check_valve.pressure_drop/100000
            },
            "Propellant": self.propellant.name,
            "Tank Material": self.tank_material.name,
            "Tank Yield Stress (MPa)": self.tank.tank_material.yield_stress / 1000000
        }

        # Write to a JSON file
        with open(f"Outputs/{file_name}.json", "w") as file:
            json.dump(data, file, indent=4)


def make_system_obtain_delta_v(initial_system, required_delta_v=30.0, payload_mass=6.0):
    pressure_guess = max(initial_system.tank.tank_propellant_pressure, initial_system.un_usable_pressure*1.3)
    delta_p = 1
    for i in range(1, 10000):

        new_system = System(
            initial_system.propellant,
            initial_system.tank_material,
            tank_pressure=pressure_guess,
            tank_temperature=initial_system.tank.tank_temperature,
            tank_diameter=initial_system.tank.diameter,
            engine_thrust=initial_system.engine.thrust,
            expansion_ratio=initial_system.engine.expansion_ratio,
            engine_inlet_pressure=initial_system.engine.inlet_pressure
        )
        new_system_delta_p = System(
            initial_system.propellant,
            initial_system.tank_material,
            tank_pressure=pressure_guess + delta_p,
            tank_temperature=initial_system.tank.tank_temperature,
            tank_diameter=initial_system.tank.diameter,
            engine_thrust=initial_system.engine.thrust,
            expansion_ratio=initial_system.engine.expansion_ratio,
            engine_inlet_pressure=initial_system.engine.inlet_pressure
        )
        derivative_at_current_value = (new_system.delta_v_with_payload(payload_mass) - new_system_delta_p.delta_v_with_payload(payload_mass))/delta_p
        """
        print(f"pressure_guess {pressure_guess/100000}")
        print(f"un_usable_pressure {new_system.un_usable_pressure/100000}")
        print(f"delta_p {delta_p}")
        print(f"deriv {new_system.tank.tank_propellant_pressure}")
        print(f"delta V available  {new_system.delta_v_with_payload(payload_mass)}")
        print(f"vol  {new_system.tank.volume}")
        print(f"delta V available dp {new_system_delta_p.delta_v_with_payload(payload_mass)}")
        print(f"required dv = {required_delta_v}")
        """

        assert derivative_at_current_value != 0
        error = (new_system.delta_v_with_payload(payload_mass)-required_delta_v)/derivative_at_current_value

        pressure_guess += error
        if pressure_guess < new_system.un_usable_pressure:
            pressure_guess = new_system.un_usable_pressure * 1.01

        if abs(error) <= new_system.delta_v_with_payload(payload_mass)*Constant.Constants.error_tolerance and i > 3:
            return new_system

    else:
        raise Exception("Could not increase pressure such that the delta V is met")


def make_system_obtain_delta_v_and_burn_time(initial_system, required_delta_v=30.0, payload_mass=6.0):
    maximum_burn_time = Constant.Constants.maximum_burn_time

    thrust_guess = 0.02
    delta_thrust = 0.0001

    for i in range(1, 300):
        new_system_input = System(
            initial_system.propellant,
            initial_system.tank_material,
            tank_pressure=Constant.Constants.initial_pressure_guess,  # Guess that is sorted out in make_system_obtain_delta_v
            tank_temperature=initial_system.tank.tank_temperature,
            tank_diameter=initial_system.tank.diameter,
            engine_thrust=thrust_guess,
            expansion_ratio=initial_system.engine.expansion_ratio,
            engine_inlet_pressure=initial_system.engine.inlet_pressure
        )
        new_system = make_system_obtain_delta_v(new_system_input, required_delta_v=required_delta_v, payload_mass=payload_mass)

        new_system_delta_thrust_input = System(
            initial_system.propellant,
            initial_system.tank_material,
            tank_pressure=Constant.Constants.initial_pressure_guess,  # Guess that is sorted out in make_system_obtain_delta_v
            tank_temperature=initial_system.tank.tank_temperature,
            tank_diameter=initial_system.tank.diameter,
            engine_thrust=thrust_guess+delta_thrust,
            expansion_ratio=initial_system.engine.expansion_ratio,
            engine_inlet_pressure=initial_system.engine.inlet_pressure
        )

        new_system_delta_thrust = make_system_obtain_delta_v(new_system_delta_thrust_input, required_delta_v=required_delta_v, payload_mass=payload_mass)

        derivative_at_current_value = (new_system.run_mission_simulation(payload_mass) - new_system_delta_thrust.run_mission_simulation(payload_mass))/delta_thrust
        error = (new_system.run_mission_simulation(payload_mass)-maximum_burn_time)/derivative_at_current_value
        thrust_guess += error
        thrust_guess = max(thrust_guess, 0.0001)

        if abs(error) <= Constant.Constants.error_tolerance and i > 3 :
            assert new_system.run_mission_simulation(payload_mass) < maximum_burn_time* 1.1
            return new_system

    else:
        raise Exception("Could not increase thrust such that the minimum burn time is met")


default_system = System(
    Propellant.Propellant("Nitrogen"),
    Material.Material("aluminium_6061_t6"),
    tank_pressure=20.0*100000.0,
    tank_temperature=300,
    tank_diameter=0.1,
    engine_thrust=0.1,
    expansion_ratio=100,
    engine_inlet_pressure=10.0*100000.0
)
system = make_system_obtain_delta_v_and_burn_time(default_system, required_delta_v=Constant.Constants.total_delta_v_required, payload_mass=Constant.Constants.dry_mass)
"""
print(f"system.tank.tank_pressure {system.tank.tank_propellant_pressure}")
print(f"system.dry_mass {system.dry_mass}kg")
print(f"system.wet_mass {system.wet_mass}kg")
print(f"system.engine.isp {system.engine.isp}s")
print(f"system.engine.thrust {system.engine.thrust} N")
print(f"system.engine.mass_flow_rate {system.engine.mass_flow_rate} kg/s")
print(f"system.engine.burntime {system.run_mission_simulation(Constant.Constants.dry_mass)}")
print(f"system.engine.deltav {system.delta_v_with_payload(Constant.Constants.dry_mass)}")
"""
import sys, math ,time
from System_Modelling import Tank, System
from Base_Objects import Propellant, Material
import Base_Objects.Constant as Constant

import matplotlib.pyplot as plt

itterations = 100

tank_diameters = [Constant.Constants.maximum_tank_diameter - i*((Constant.Constants.maximum_tank_diameter-Constant.Constants.minimum_tank_diameter)/itterations) for i in range(0, itterations)]

propellant = Constant.Constants.simulation_propellant
material = Constant.Constants.simulation_material
temperature = Constant.Constants.temperature
engine_feed_pressure = Constant.Constants.engine_feed_pressure
required_delta_V = Constant.Constants.total_delta_v_required
print(material)

dry_mass = []
wet_mass = []
systems = []

optimum_system = None

for i in range(len(tank_diameters)):

    # Loading Bar
    bar = "█" * i + "-" * (len(tank_diameters) - i - 1)
    sys.stdout.write(f"\r|{bar}| {i}%")
    sys.stdout.flush()

    default_system = System.System(
        Propellant.Propellant(propellant),
        Material.Material(material),
        tank_pressure=Constant.Constants.initial_pressure_guess,
        tank_temperature=temperature,
        tank_diameter=tank_diameters[i],
        engine_thrust=0.1,
        expansion_ratio=1000,
        engine_inlet_pressure=engine_feed_pressure
    )

    system = System.make_system_obtain_delta_v_and_burn_time(default_system, required_delta_v=Constant.Constants.total_delta_v_required, payload_mass=Constant.Constants.dry_mass)

    dry_mass.append(system.dry_mass)
    wet_mass.append(system.wet_mass)
    systems.append(system)
    if optimum_system is None or system.wet_mass < optimum_system.wet_mass:
        optimum_system = system


    print(f"Engine Area = {system.engine.throat_area}")
plt.figure(f"Propellant:{propellant}    Tank Material:{material}")
plt.title(f"Propellant:{propellant.upper()}     Tank Material:{material.upper()}\n{round(Constant.Constants.total_delta_v,3)}m/s Delta V for {Constant.Constants.dry_mass}kg")
plt.plot(tank_diameters, dry_mass, color='red', label="dry mass")
plt.plot(tank_diameters, wet_mass, color='blue', label="wet mass")
plt.plot(tank_diameters, [i.dry_mass-i.tank.unusable_propellant_mass for i in systems], linestyle='dotted', color='green', label="Dry mass without any fuel")

plt.hlines(optimum_system.dry_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='red', label=f"Minimum dry mass: {round(optimum_system.dry_mass*1000,1)}g")
plt.hlines(optimum_system.wet_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='blue', label=f"Minimum wet mass: {round(optimum_system.wet_mass*1000,1)}g")
plt.hlines(optimum_system.dry_mass-optimum_system.tank.unusable_propellant_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='green', label=f"Minimum unusable fuel mass: {round(optimum_system.tank.unusable_propellant_mass*1000,1)}g")
plt.vlines(optimum_system.tank.diameter, ymin=min(dry_mass), ymax=max(wet_mass), linestyle='dashed', color='blue', label=f"Diameter for minimum wet mass: {round(optimum_system.tank.diameter*1000,1)}mm")

plt.xlabel("Tank Diameter (m)")
plt.ylabel("Mass (kg)")
plt.legend()


optimum_system.dump_json_file()


plt.show()
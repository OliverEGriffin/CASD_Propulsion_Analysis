import sys, math ,time
from System_Modelling import Tank, System
from Base_Objects import Propellant, Material
import Base_Objects.Constant as Constant

import matplotlib.pyplot as plt

def suite_run(material, propellant):
    max_itterations = 100

    tank_diameters = [Constant.Constants.maximum_tank_diameter - i*((Constant.Constants.maximum_tank_diameter-Constant.Constants.minimum_tank_diameter)/max_itterations) for i in range(0, max_itterations)]

    propellant = propellant
    material = material
    temperature = Constant.Constants.temperature
    engine_feed_pressure = Constant.Constants.engine_feed_pressure
    required_delta_V = Constant.Constants.total_delta_v_required

    systems = []
    extending_flag = False
    optimum_system = None
    itterations = 0

    while True:

        # Loading Bar
        bar = "█" * itterations + "-" * (len(tank_diameters) - itterations - 1)
        sys.stdout.write(f"\r|{bar}| {itterations}%")
        sys.stdout.flush()

        default_system = System.System(
            Propellant.Propellant(propellant),
            Material.Material(material),
            tank_pressure=Constant.Constants.initial_pressure_guess,
            tank_temperature=temperature,
            tank_diameter=tank_diameters[itterations],
            engine_thrust=0.1,
            expansion_ratio=1000,
            engine_inlet_pressure=engine_feed_pressure
        )

        system = System.make_system_obtain_delta_v_and_burn_time(default_system, required_delta_v=Constant.Constants.total_delta_v_required, payload_mass=Constant.Constants.dry_mass)
        systems.append(system)

        if optimum_system is None or system.wet_mass < optimum_system.wet_mass:
            optimum_system = system

        if itterations > 0.98 * len(tank_diameters) and system.tank.diameter > 12 * system.tank.thickness:
            min_td = min(tank_diameters)
            tank_diameters.append(0.99 * min_td)
            extending_flag = True
        elif extending_flag:
            break


        if itterations > max_itterations+100 or itterations >= len(tank_diameters):
            break
        itterations += 1
    tank_diameters = [i.tank.outer_diameter for i in systems]
    plt.figure(f"Propellant_{propellant}    Tank Material_{material}")
    plt.rcParams['font.family'] = 'Times New Roman'
    plt.title(f"Propellant:{propellant.upper()}     Tank Material:{material.upper()}")#\n{round(Constant.Constants.total_delta_v,3)}m/s Delta V for {Constant.Constants.dry_mass}kg")
    plt.plot(tank_diameters, [i.dry_mass for i in systems], color='red', label=f"Dry mass (Minimum Dry Mass: {round(optimum_system.dry_mass*1000,1)}g)")
    plt.plot(tank_diameters, [i.wet_mass for i in systems], color='blue', label=f"Wet mass (Minimum Wet Mass: {round(optimum_system.wet_mass*1000,1)}g)")
    plt.plot(tank_diameters, [i.dry_mass-i.tank.unusable_propellant_mass for i in systems], linestyle='dashed', color='green', label="Dry mass with no fuel")

    # plt.hlines(optimum_system.dry_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='red', label=f"Minimum dry mass: {round(optimum_system.dry_mass*1000,1)}g")
    # plt.hlines(optimum_system.wet_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='blue', label=f"Minimum wet mass: {round(optimum_system.wet_mass*1000,1)}g")
    # plt.hlines(optimum_system.dry_mass-optimum_system.tank.unusable_propellant_mass, xmin=min(tank_diameters), xmax=max(tank_diameters), linestyle='dashed', color='green', label=f"Minimum unusable fuel mass: {round(optimum_system.tank.unusable_propellant_mass*1000,1)}g")
    plt.vlines(optimum_system.tank.outer_diameter, ymin=0, ymax=optimum_system.dry_mass, linestyle='dotted', color='orange', label=f"Outer Diameter for minimum wet mass: {round(optimum_system.tank.diameter*1000,1)}mm")
    plt.vlines(optimum_system.tank.outer_diameter, ymin=optimum_system.dry_mass, ymax=optimum_system.wet_mass, linestyle='dashed', color='orange', label=f"Fuel Mass")
    plt.ylim(0, max([i.wet_mass for i in systems])*1.05)
    plt.xlabel("Tank Diameter (m)")
    plt.ylabel("Mass (kg)")
    plt.grid(True)
    plt.legend()

    optimum_system.dump_json_file(f"Propellant_{propellant}_Tank Material_{material}")


for i in Material.materials:

    if not Material.Material(i).ignore:
        suite_run(i, Constant.Constants.simulation_propellant)

plt.show()
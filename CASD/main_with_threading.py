
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #
# ---- WARNING FILE DEPRECATED  ----    #






import sys, math ,time
from System_Modelling import Tank, System
from Base_Objects import Propellant, Material
import Base_Objects.Constant as Constant
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt


itterations = 100

tank_diameters = [Constant.Constants.minimum_tank_diameter + i*((Constant.Constants.maximum_tank_diameter-Constant.Constants.minimum_tank_diameter)/itterations) for i in range(0, itterations)]

pressure = 10e9
un_usable_pressure = 10e7
propellant = "nitrogen"
material = "aluminium"
temperature = 300.0
required_delta_V = 30.0
dry_mass = []
wet_mass = []

def build_system(tank_diameter):
    default_system = System.System(
        Propellant.Propellant("Nitrogen"),
        Material.Material("aluminium"),
        tank_pressure=120.0 * 10e5,
        tank_temperature=300,
        tank_diameter=tank_diameter,
        engine_thrust=0.1,
        expansion_ratio=100,
        engine_inlet_pressure=3.0 * 10e5
    )

    system = System.make_system_obtain_delta_v_and_burn_time(
        default_system,
        required_delta_v=Constant.Constants.total_delta_v_required,
        payload_mass=Constant.Constants.dry_mass
    )

    return system.dry_mass, system.wet_mass, tank_diameter


with ThreadPoolExecutor() as executor:
    results = list(executor.map(build_system, tank_diameters))
plotable_tank_diameters = []
# Unpack results (preserves order)
for d, w, t in results:
    dry_mass.append(d)
    wet_mass.append(w)
    plotable_tank_diameters.append(w)


plt.plot(plotable_tank_diameters,dry_mass,color='red')
plt.plot(plotable_tank_diameters,wet_mass,color='blue')

print(dry_mass)
print(wet_mass)
plt.show()
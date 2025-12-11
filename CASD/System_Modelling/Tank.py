from Base_Objects import Propellant, Material
import math
import Base_Objects.Constant as Constant


class Tank:
    def __init__(self,
                 tank_propellant,
                 tank_material,
                 diameter=0.1,
                 tank_propellant_pressure=10e7,
                 tank_unusable_pressure=10e6,
                 tank_temperature=300,
                 non_spherical_safety_factor=1.1
                 ):

        burst_safety_factor = Constant.Constants.burst_safety_factor
        # Basic Tank Parameter Inputs
        self.diameter = diameter
        self.tank_propellant_pressure = tank_propellant_pressure
        self.tank_unusable_pressure = tank_unusable_pressure

        if not(self.tank_propellant_pressure > self.tank_unusable_pressure):
            print(f"FINAL TANK DIAMETER BEFORE CRASH = {self.diameter*1000}mm")
            print(f"FINAL TANK PRESSURE BEFORE CRASH = {self.tank_propellant_pressure/100000}bar")
            print(f"FINAL TANK UNUSABLE PRESSURE BEFORE CRASH = {self.tank_unusable_pressure/100000}bar")
        assert self.tank_propellant_pressure > self.tank_unusable_pressure

        self.tank_propellant = tank_propellant
        self.tank_material = tank_material
        self.tank_temperature = tank_temperature

        # Safety Factors
        self.burst_safety_factor = burst_safety_factor  # Accounts for the safety factor due to numerous factors
        self.non_spherical_safety_factor = non_spherical_safety_factor  # Accounts for the safety factor due Non - spherical-ness i.e. bumps and cutouts

        self.thickness_violation = False
        # Calculations
        self.thickness = self.calculate_spherical_tank_thickness(
            yield_stress=self.tank_material.yield_stress,
            pressure=self.tank_propellant_pressure,
            diameter=self.diameter,
            safety_factor=self.burst_safety_factor*self.non_spherical_safety_factor
        )
        self.outer_diameter = self.diameter + self.thickness
        self.inner_diameter = self.diameter - self.thickness
        self.volume = calculate_spherical_tank_volume(
            diameter=self.diameter,
            thickness=self.thickness
        )

        self.tank_mass = calculate_spherical_tank_mass(
            diameter=self.diameter,
            thickness=self.thickness,
            material_density=self.tank_material.density
        )

        self.total_propellant_mass = calculate_propellant_mass_at_pressure(
            volume=self.volume,
            propellant_molecular_mass=self.tank_propellant.molecular_mass,
            propellant_specific_gas_constant=self.tank_propellant.specific_gas_constant,
            temperature=self.tank_temperature,
            pressure=self.tank_propellant_pressure
        )

        self.unusable_propellant_mass = calculate_propellant_mass_at_pressure(
            volume=self.volume,
            propellant_molecular_mass=self.tank_propellant.molecular_mass,
            propellant_specific_gas_constant=self.tank_propellant.specific_gas_constant,
            temperature=self.tank_temperature,
            pressure=self.tank_unusable_pressure
        )

        # This is the total mass of propellant that can be used that is above the minimum operating pressure
        self.usable_propellant_mass = self.total_propellant_mass - self.unusable_propellant_mass

        assert self.usable_propellant_mass > 0

        #assert self.usable_propellant_mass > 0
        # This is the effective dry mass of the tank i.e. the tank mass and unusable propellant
        self.dry_mass = self.tank_mass + self.unusable_propellant_mass

        # This is the total mass fully loaded
        self.wet_mass = self.tank_mass + self.total_propellant_mass

        assert self.dry_mass < self.wet_mass

    def calculate_spherical_tank_thickness(
            self,
            yield_stress=10e9,
            pressure=10e7,
            diameter=10e-2,
            safety_factor=1.0
            ):

        thickness = (pressure * diameter)/(4.0 * safety_factor * yield_stress)  # Spherical Tank Thickness for a thin wall pressure vessel


        assert safety_factor >= 1.0

        assert thickness > 0
        try:
            if diameter/thickness < 10.0:
                self.thickness_violation = True
                raise ValueError("Tank thickness is to thick - Thin pressure vessel theory may not apply")

        except ValueError as e:
            print(f"Warning: {e}")

        return thickness


def calculate_spherical_tank_volume(
        diameter=10e-2,
        thickness=10e-4
        ):

    volume = math.pow(diameter-thickness, 3.0)*math.pi/6.0

    assert volume > 0

    return volume


def calculate_spherical_tank_mass(
        diameter=10e-2,
        thickness=10e-4,
        material_density=10e3
        ):
    # Assume a thin tank i.e. Wall volume is ≈ surface_area * thickness
    assert thickness > 0
    assert diameter > 0

    volume = (math.pow(diameter + thickness, 3.0)-math.pow(diameter - thickness, 3.0)) * math.pi / 6.0
    mass = material_density * volume

    assert mass > 0

    return mass


def calculate_propellant_mass_at_pressure(
        volume=10e-3,
        propellant_molecular_mass=4,
        propellant_specific_gas_constant=10e2,
        temperature=10e3,
        pressure=10e7
        ):

    # Find the density of the propellant
    propellant_density = (pressure*propellant_molecular_mass)/(propellant_specific_gas_constant*temperature)

    return propellant_density * volume

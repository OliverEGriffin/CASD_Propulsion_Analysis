import json
import os


base_dir = os.path.dirname(os.path.abspath(__file__))  # Base_Objects/Constants/
inputs_dir = os.path.join(base_dir, "..", "Inputs")  # Go up 1 level, then Inputs
json_path = os.path.abspath(os.path.join(inputs_dir, "Materials.json"))

with open(json_path, "r") as f:
    materials = json.load(f)


class Material:
    def __init__(self, name):
        self.name = name.lower()
        # Create the propellant self.name based upon info in Propellants
        try:
            if self.name not in materials:
                raise KeyError(f"'{self.name}' is not a material in Inputs/Materials.json")

            self.ignore = materials[self.name]["Ignore Material"]
            self.density = materials[self.name]["Density"]
            self.yield_stress = materials[self.name]["Yield Stress"]

        except KeyError as e:
            print(f"ERROR: {e}")


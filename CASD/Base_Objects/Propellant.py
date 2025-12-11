import json
import os


class Propellant:
    def __init__(self, name):
        self.name = name.lower()
        base_dir = os.path.dirname(os.path.abspath(__file__))  # Base_Objects/Constants/
        inputs_dir = os.path.join(base_dir, "..", "Inputs")  # Go up 1 level, then Inputs

        json_path = os.path.abspath(os.path.join(inputs_dir, "Propellants.json"))
        # Create the propellant self.name based upon info in Propellants
        with open(json_path, "r") as f:
            data = json.load(f)
        try:
            if self.name not in data:
                raise KeyError(f"'{self.name}' is not a propellant in Inputs/Propellants.json")

            self.molecular_mass = data[self.name]["Molecular Mass"]
            self.specific_gas_constant = data[self.name]["Specific Gas Constant"]
            self.specific_heat_ratio = data[self.name]["Specific Heat Ratio"]

        except KeyError as e:
            print(f"ERROR: {e}")


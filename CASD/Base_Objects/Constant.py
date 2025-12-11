# Used ChatGPT to get import as class
from types import SimpleNamespace
import json
import os

base_dir = os.path.dirname(os.path.abspath(__file__))  # Base_Objects/Constants/
inputs_dir = os.path.join(base_dir, "..", "Inputs")     # Go up 1 level, then Inputs

# Load first JSON
json_path = os.path.abspath(os.path.join(inputs_dir, "Constants.json"))
with open(json_path, "r") as f:
    Constants = json.load(f, object_hook=lambda d: SimpleNamespace(**d))

# Load second JSON and merge into Constants
json_path = os.path.abspath(os.path.join(inputs_dir, "SubSystemInputs.json"))
with open(json_path, "r") as f:
    subsystem = json.load(f, object_hook=lambda d: SimpleNamespace(**d))

# Merge attributes
for key, value in vars(subsystem).items():
    setattr(Constants, key, value)

Constants.mission_burns = [vars(obj) for obj in Constants.mission_burns]
Constants.total_delta_v = sum([i["delta_v"] for i in Constants.mission_burns])
Constants.total_delta_v_required = Constants.total_delta_v * Constants.excess_delta_v

"""Load the byte mirror of frontend/src/designs/picture-first/draws.json.

The frontend original owns both immutable rendering compatibility and the separate
new-write capability projection. This package resource is policy data, not a schema
replacement; the service still runs normal schema and layout security validation.
"""
import json
from importlib.resources import files

DRAWS = json.loads(files("app.cms").joinpath("picture_first_draws.json").read_text())

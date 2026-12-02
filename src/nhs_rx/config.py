"""Load project settings from config/settings.yaml.

Keeping settings in one YAML file means nobody has to dig through code to change
a URL or a threshold - it is the "control panel" for the project.
"""

from pathlib import Path

import yaml

# The project folder is two levels above this file (src/nhs_rx/config.py)
REPO_ROOT = Path(__file__).resolve().parents[1]
SETTINGS_FILE = REPO_ROOT / "config" / "settings.yaml"


def load_settings(path=SETTINGS_FILE) -> dict:
    """Read config/settings.yaml and return it as a Python dictionary."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)  # YAML text -> Python dictionary

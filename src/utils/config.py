from pathlib import Path
from typing import Any
import yaml

def load_config(config_path: str = "configs/config.yaml") -> dict[str, Any]:
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    with open(path, "r") as f:
        return yaml.safe_load(f)

def get_project_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent

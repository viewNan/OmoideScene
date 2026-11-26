"""Load backend-only configuration, independently of the working directory."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), override=False)


def require_env(name):
    value = os.environ.get(name)
    if not value or not value.strip():
        raise ValueError(f"Missing {name}; configure project_env/.env")
    return value

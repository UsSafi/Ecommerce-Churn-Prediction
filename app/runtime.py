"""Persistent configuration access for the local application."""

import json
from pathlib import Path


def find_project_root():
    filename = "reports/12_streamlit_application_development_config.json"

    for start in [Path.cwd(), Path(__file__).parent]:
        current = start.resolve()

        for directory in [current, *current.parents]:
            if (directory / filename).is_file():
                return directory

    raise FileNotFoundError("Phase 9 project configuration not found.")


def load_configuration():
    root = find_project_root()
    path = root / "reports/12_streamlit_application_development_config.json"

    return json.loads(path.read_text(encoding="utf-8-sig"))


def get_application_pages(config):
    return config["application_scope"]["Pages"]


def get_application_status(config):
    return {
        "Champion": config["frozen_champion_algorithm"],
        "Development_Mode": "Local",
        "Inference_Authorized": config["model_inference_authorized"],
        "Public_Release_Approved": config["public_release_approved"]
    }

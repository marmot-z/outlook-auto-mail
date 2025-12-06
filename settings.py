import os

runtime_settings: dict = {}

def set_runtime(settings: dict) -> None:
    global runtime_settings
    runtime_settings = settings.copy()

def get_runtime() -> dict:
    return runtime_settings.copy()

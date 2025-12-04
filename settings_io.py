import os

def load_settings(file_path: str) -> dict:
    if not os.path.exists(file_path):
        return {}
    data: dict = {}
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
    return data

def save_settings(file_path: str, settings: dict) -> None:
    lines = []
    for k in ["subject", "body", "toEmail", "loop", "interval", "sendTime"]:
        if k in settings:
            lines.append(f"{k}={settings[k]}\n")
    with open(file_path, "w", encoding="utf-8") as f:
        f.writelines(lines)

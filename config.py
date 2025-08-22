from dataclasses import dataclass
from typing import Any, List
import yaml

@dataclass
class ChannelSpec:
    name: str
    index: int
    unit: str = ""
    scale: float = 1.0
    offset: float = 0.0
    color: Any = None
    width: float = 1.5

class Config:
    def __init__(self, path="config.yaml"):
        self.path = path
        self.reload()

    def reload(self):
        with open(self.path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        self.app = cfg.get("app", {})
        self.data_sources = cfg.get("data_sources", [])
        self.channels = cfg.get("channels", [])
        self.derived = cfg.get("derived", [])
        self.plots = cfg.get("plots", [])
        self.layout = cfg.get("layout", {})
        self.control_groups = cfg.get("control_groups", [])
        self.controls = cfg.get("controls", [])
        self.senders = cfg.get("senders", [])
        self.logging = cfg.get("logging", {"enabled": False})

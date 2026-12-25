"""Chạy: python -m fire_commander [đường_dẫn_bản_đồ]"""

import sys
from pathlib import Path

from .controller.maps import load_map
from .controller.session import Session
from .view.app import App

DEFAULT_MAP = Path(__file__).resolve().parents[1] / "data" / "map01.txt"

App(Session(load_map(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MAP))).run()

"""V3 dynamic verification shares the bounded browser lifecycle."""

import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).with_name("browser_ci.py")), run_name="__main__")

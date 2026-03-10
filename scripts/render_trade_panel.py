"""Render the local HTML trade execution panel."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ui.trade_panel import render_trade_panel


if __name__ == "__main__":
    output = render_trade_panel()
    print(output)

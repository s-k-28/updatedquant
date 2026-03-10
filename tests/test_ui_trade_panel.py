from pathlib import Path

from src.ui.trade_panel import render_trade_panel


def test_render_trade_panel_creates_visual_html(tmp_path):
    out = tmp_path / "panel.html"
    path = render_trade_panel(output_path=str(out))
    content = Path(path).read_text(encoding="utf-8")

    assert "Trade Execution Panel" in content
    assert "Execute BUY" in content
    assert "PaperTradingExecutor.place_order" in content

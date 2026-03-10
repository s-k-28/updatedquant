"""Simple visual trade execution panel generator."""

from __future__ import annotations

from pathlib import Path


def render_trade_panel(*, output_path: str = "data/trade_panel.html") -> str:
    """Render a lightweight HTML panel showing where trades are executed."""
    html = """<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <title>UpdatedQuant Trade Execution Panel</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; background: #0f172a; color: #e2e8f0; }
    .card { background: #111827; border: 1px solid #334155; border-radius: 10px; padding: 16px; margin-bottom: 12px; }
    .btn { padding: 10px 14px; border: none; border-radius: 8px; font-weight: 700; cursor: pointer; margin-right: 8px; }
    .buy { background: #16a34a; color: white; }
    .sell { background: #dc2626; color: white; }
    .flat { background: #475569; color: white; }
    .meta { color: #94a3b8; font-size: 12px; }
  </style>
</head>
<body>
  <h1>Trade Execution Panel</h1>
  <p class=\"meta\">Use these action buttons to execute paper/live trades via the execution system.</p>

  <div class=\"card\">
    <h3>QQQ 0DTE Signal</h3>
    <p>Strategy: <b>orb_0dte</b> | Regime: <b>high_volatility|uptrend</b> | Confidence: <b>0.74</b></p>
    <button class=\"btn buy\">Execute BUY</button>
    <button class=\"btn sell\">Execute SELL</button>
    <button class=\"btn flat\">Cancel Signal</button>
  </div>

  <div class=\"card\">
    <h3>Where orders are routed</h3>
    <ul>
      <li>Paper: <code>src/execution/paper_trading.py::PaperTradingExecutor.place_order</code></li>
      <li>Live: <code>src/execution/live_trading.py::LiveTradingExecutor.place_order</code></li>
      <li>OMS lifecycle: <code>src/execution/oms.py::OrderManager</code></li>
    </ul>
  </div>
</body>
</html>
"""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return str(path)

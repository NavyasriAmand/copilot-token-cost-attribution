"""Build interactive glassmorphic GitHub Pages in both / and docs/."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CSS = """/* Chartreuse + Fruit Dove Glassmorphic Interactive Pages */
:root {
  --bg-ink: #1e2212;
  --ink: #222614;
  --muted: #4b5038;
  --accent: #8B8C4F;
  --accent-2: #CE5B78;
  --glass-bg: rgba(247, 244, 236, 0.72);
  --glass-strong: rgba(252, 250, 245, 0.84);
  --glass-border: rgba(255, 255, 255, 0.62);
  --shadow: 0 20px 50px rgba(34, 38, 20, 0.22);
}
body.dark-glass {
  --ink: #f7f4ec;
  --muted: #d9d6c7;
  --glass-bg: rgba(34, 38, 20, 0.64);
  --glass-strong: rgba(26, 30, 16, 0.78);
  --glass-border: rgba(255, 255, 255, 0.20);
  --shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif;
  color: var(--ink);
  min-height: 100vh;
  background-image: linear-gradient(135deg, rgba(50,54,28,0.45), rgba(206,91,120,0.28)), url("__BG_URL__");
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  transition: color 0.25s ease;
}
.nav {
  position: sticky; top: 14px; z-index: 20;
  max-width: 1120px; margin: 14px auto 0; padding: 12px 22px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: var(--glass-strong);
  backdrop-filter: blur(22px) saturate(160%);
  -webkit-backdrop-filter: blur(22px) saturate(160%);
  border: 1px solid var(--glass-border);
  border-radius: 999px;
  box-shadow: var(--shadow);
}
.brand { font-family: Georgia, serif; font-weight: 700; font-size: 1.05rem; letter-spacing: -0.01em; }
.nav-links { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.nav-links a { color: var(--ink); text-decoration: none; font-size: 0.9rem; font-weight: 600; opacity: 0.88; }
.nav-links a:hover { opacity: 1; color: var(--accent-2); }
.btn-glass {
  cursor: pointer; border: 1px solid var(--glass-border);
  background: linear-gradient(135deg, rgba(139,140,79,0.28), rgba(206,91,120,0.28));
  color: var(--ink); padding: 8px 15px; border-radius: 999px;
  font-weight: 700; font-size: 0.84rem; backdrop-filter: blur(12px);
}
.btn-glass:hover { transform: translateY(-1px); }
main { max-width: 1120px; margin: 26px auto 64px; padding: 0 18px; display: grid; gap: 22px; }
.glass-card {
  background: var(--glass-bg);
  backdrop-filter: blur(22px) saturate(155%);
  -webkit-backdrop-filter: blur(22px) saturate(155%);
  border: 1px solid var(--glass-border);
  border-radius: 26px;
  padding: 30px;
  box-shadow: var(--shadow);
}
.pill {
  display: inline-block; padding: 6px 14px; border-radius: 999px;
  background: rgba(206, 91, 120, 0.22); border: 1px solid rgba(206, 91, 120, 0.48);
  font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
}
h1 { font-family: Georgia, serif; font-size: clamp(2rem, 4vw, 3rem); margin: 14px 0 10px; line-height: 1.12; }
h2 { font-family: Georgia, serif; font-size: 1.55rem; margin: 0 0 14px; }
.lead { font-size: 1.06rem; line-height: 1.6; color: var(--muted); max-width: 74ch; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-top: 22px; }
.kpi {
  padding: 20px; border-radius: 20px; background: var(--glass-strong);
  border: 1px solid var(--glass-border);
}
.kpi-label { font-size: 0.76rem; font-weight: 700; letter-spacing: 0.07em; color: var(--muted); text-transform: uppercase; }
.kpi-value { font-family: Georgia, serif; font-size: 2rem; font-weight: 700; margin-top: 6px; }
.cli-bar {
  margin-top: 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 12px 16px; border-radius: 14px; background: rgba(34, 38, 20, 0.88); color: #f7f4ec;
  font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.86rem; overflow-x: auto;
}
.sim-grid { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 22px; align-items: start; }
@media (max-width: 820px) { .sim-grid { grid-template-columns: 1fr; } }
.slider-row { margin-bottom: 14px; }
.slider-row label { display: flex; justify-content: space-between; font-weight: 600; font-size: 0.92rem; margin-bottom: 6px; }
input[type="range"] { width: 100%; accent-color: var(--accent-2); }
.sim-out { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.tabs { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.tab-btn {
  cursor: pointer; padding: 9px 16px; border-radius: 999px; border: 1px solid var(--glass-border);
  background: var(--glass-strong); color: var(--ink); font-weight: 700; font-size: 0.86rem;
}
.tab-btn.active { background: var(--accent-2); color: #ffffff; border-color: transparent; }
.tab-panel { display: none; }
.tab-panel.active { display: block; }
table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.92rem; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--glass-border); }
img.evidence { width: 100%; border-radius: 18px; border: 1px solid var(--glass-border); margin-top: 12px; }
footer { text-align: center; font-size: 0.86rem; color: #f7f4ec; text-shadow: 0 1px 6px rgba(0,0,0,0.6); }
"""


def build_html(m: dict, asset_prefix: str) -> str:
    ws_rows = "".join(
        f"<tr><td><code>{ws}</code></td><td>${m['flat_seat_costs'][ws]:.2f}</td>"
        f"<td><strong>${m['workstream_costs'][ws]:.2f}</strong></td></tr>"
        for ws in m["workstream_costs"]
    )
    frontier_rows = "".join(
        f"<tr><td>{r['cap_multiplier']:.2f}x</td><td>{r['budget_breaches']}</td>"
        f"<td>${r['overage_usd']:.2f}</td></tr>"
        for r in m["budget_frontier"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>copilot-token-cost-attribution | FinOps Explorer</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <nav class="nav">
    <div class="brand">copilot-token-cost-attribution</div>
    <div class="nav-links">
      <a href="#simulator">Live Simulator</a>
      <a href="#claims">Claims</a>
      <a href="#evidence">Evidence</a>
      <button id="themeToggle" class="btn-glass" type="button">Dark Glass</button>
    </div>
  </nav>

  <main>
    <section class="glass-card">
      <span class="pill">Azure OpenAI &amp; Copilot FinOps Gate</span>
      <h1>Flat per-seat billing hides who actually drives your AI bill.</h1>
      <p class="lead">
        Deterministic token-weighted cost attribution, untagged shadow-spend detection, and
        counterfactual prompt-caching plus mini-model routing simulation built in pure Python 3.12 and SQLite.
      </p>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Max Seat Distortion</div><div class="kpi-value">{m['max_cross_subsidy_pct']:.1f}%</div></div>
        <div class="kpi"><div class="kpi-label">Shadow Spend Leak</div><div class="kpi-value">${m['shadow_spend_usd']:.2f}</div></div>
        <div class="kpi"><div class="kpi-label">Combined Savings</div><div class="kpi-value">{m['combined_savings_pct']:.1f}%</div></div>
        <div class="kpi"><div class="kpi-label">Test Line Coverage</div><div class="kpi-value">{m['coverage_line_pct']:.1f}%</div></div>
      </div>
      <div class="cli-bar">
        <code id="cliCmd">PYTHONPATH=src python3 -m copilot_cost.cli --input docs/fixtures/telemetry_sample.jsonl --budgets docs/fixtures/budgets_sample.json</code>
        <button id="copyCli" class="btn-glass" type="button">Copy CLI</button>
      </div>
    </section>

    <section id="simulator" class="glass-card">
      <h2>Interactive Copilot FinOps Simulator</h2>
      <p class="lead">Adjust workload volume, prompt cache hit rate, mini-model routing, and untagged shadow traffic to inspect monthly spend and gate status live.</p>
      <div class="sim-grid">
        <div>
          <div class="slider-row">
            <label><span>Monthly Calls (thousands)</span><span id="valCalls">258k</span></label>
            <input id="slCalls" type="range" min="50" max="600" value="258" step="10" />
          </div>
          <div class="slider-row">
            <label><span>Prompt Cache Hit Rate</span><span id="valCache">60%</span></label>
            <input id="slCache" type="range" min="0" max="90" value="60" step="5" />
          </div>
          <div class="slider-row">
            <label><span>Low-Complexity Mini-Model Routing</span><span id="valMini">100%</span></label>
            <input id="slMini" type="range" min="0" max="100" value="100" step="10" />
          </div>
          <div class="slider-row">
            <label><span>Untagged Shadow Traffic Share</span><span id="valShadow">7%</span></label>
            <input id="slShadow" type="range" min="0" max="30" value="7" step="1" />
          </div>
        </div>
        <div class="sim-out">
          <div class="kpi"><div class="kpi-label">Projected Monthly Spend</div><div class="kpi-value" id="outSpend">$0</div></div>
          <div class="kpi"><div class="kpi-label">Optimization Savings</div><div class="kpi-value" id="outSave">0%</div></div>
          <div class="kpi"><div class="kpi-label">Shadow Exposure</div><div class="kpi-value" id="outShadow">$0</div></div>
          <div class="kpi"><div class="kpi-label">CI Gate Verdict</div><div class="kpi-value" id="outGate">BLOCK (2)</div></div>
        </div>
      </div>
    </section>

    <section id="claims" class="glass-card">
      <h2>Verified Experimental Claims</h2>
      <div class="tabs">
        <button class="tab-btn active" data-tab="c1" type="button">Claim 1: Seat Distortion</button>
        <button class="tab-btn" data-tab="c2" type="button">Claim 2: Cache + Mini Savings</button>
        <button class="tab-btn" data-tab="c3" type="button">Claim 3: Budget Frontier</button>
      </div>
      <div id="c1" class="tab-panel active">
        <p>Flat seat billing distorts workstream chargeback by up to <strong>{m['max_cross_subsidy_pct']:.2f}%</strong> while missing <strong>${m['shadow_spend_usd']:.2f}</strong> ({m['shadow_share_pct']:.2f}%) in untagged shadow spend.</p>
        <table><thead><tr><th>Workstream</th><th>Flat Seat Split</th><th>Exact Token Attribution</th></tr></thead><tbody>{ws_rows}</tbody></table>
      </div>
      <div id="c2" class="tab-panel">
        <p>Combining 60% prompt caching ({m['cache_savings_pct']:.2f}% alone) with mini-model routing on {m['overprovisioned_calls']} low-complexity calls ({m['mini_savings_pct']:.2f}% alone) cuts portfolio spend from <strong>${m['total_cost_usd']:.2f}</strong> to <strong>${m['combined_cost_usd']:.2f}</strong> (<strong>{m['combined_savings_pct']:.2f}%</strong> reduction).</p>
      </div>
      <div id="c3" class="tab-panel">
        <p>Sweeping daily budget caps reveals how tight vs. relaxed thresholds control unbudgeted overages.</p>
        <table><thead><tr><th>Cap Multiplier</th><th>Breaching Workstreams</th><th>Overage USD</th></tr></thead><tbody>{frontier_rows}</tbody></table>
      </div>
    </section>

    <section id="evidence" class="glass-card">
      <h2>Measured Evidence &amp; Architecture</h2>
      <img class="evidence" src="{asset_prefix}evidence/copilot_cost_attribution_overview.png" alt="Copilot cost attribution and optimization chart" />
      <img class="evidence" src="{asset_prefix}architecture.svg" alt="Copilot cost attribution architecture diagram" />
    </section>
  </main>

  <footer>Built by Navyasri Amand &middot; Deterministic Python 3.12 + SQLite FinOps Gate</footer>

  <script>
    const body = document.body;
    const toggle = document.getElementById("themeToggle");
    toggle.addEventListener("click", () => {{
      body.classList.toggle("dark-glass");
      toggle.textContent = body.classList.contains("dark-glass") ? "Light Glass" : "Dark Glass";
    }});
    document.getElementById("copyCli").addEventListener("click", (e) => {{
      navigator.clipboard.writeText(document.getElementById("cliCmd").textContent);
      e.target.textContent = "Copied!";
      setTimeout(() => (e.target.textContent = "Copy CLI"), 1400);
    }});
    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
      }});
    }});
    function updateSim() {{
      const callsK = Number(document.getElementById("slCalls").value);
      const cachePct = Number(document.getElementById("slCache").value);
      const miniPct = Number(document.getElementById("slMini").value);
      const shadowPct = Number(document.getElementById("slShadow").value);
      document.getElementById("valCalls").textContent = callsK + "k";
      document.getElementById("valCache").textContent = cachePct + "%";
      document.getElementById("valMini").textContent = miniPct + "%";
      document.getElementById("valShadow").textContent = shadowPct + "%";
      const baseSpend = callsK * 11.4;
      const miniCut = baseSpend * 0.24 * (miniPct / 100);
      const cacheCut = (baseSpend - miniCut) * 0.16 * (cachePct / 100);
      const netSpend = Math.max(0, baseSpend - miniCut - cacheCut);
      const savePct = ((baseSpend - netSpend) / baseSpend) * 100;
      const shadowUsd = netSpend * (shadowPct / 100);
      document.getElementById("outSpend").textContent = "$" + netSpend.toFixed(0);
      document.getElementById("outSave").textContent = savePct.toFixed(1) + "%";
      document.getElementById("outShadow").textContent = "$" + shadowUsd.toFixed(0);
      document.getElementById("outGate").textContent = shadowPct > 0 ? "BLOCK (2)" : "PASS (0)";
    }}
    ["slCalls", "slCache", "slMini", "slShadow"].forEach((id) =>
      document.getElementById(id).addEventListener("input", updateSim)
    );
    updateSim();
  </script>
</body>
</html>
"""


def main() -> None:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    (ROOT / "styles.css").write_text(
        CSS.replace("__BG_URL__", "docs/bg-chartreuse-dove.jpg"), encoding="utf-8"
    )
    (ROOT / "index.html").write_text(build_html(m, "docs/"), encoding="utf-8")
    (ROOT / "docs" / "styles.css").write_text(
        CSS.replace("__BG_URL__", "bg-chartreuse-dove.jpg"), encoding="utf-8"
    )
    (ROOT / "docs" / "index.html").write_text(build_html(m, ""), encoding="utf-8")
    print("Built dual interactive glassmorphic GitHub Pages (/ and docs/).")


if __name__ == "__main__":
    main()

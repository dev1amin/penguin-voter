"""
[RK47] Painel web do penguin voter.
Mostra "Hoje: X/1000", total de sempre, status e ultimos dias.
Le o mesmo stats.json que o bot escreve.
"""
import os
import datetime
from flask import Flask, jsonify
import stats

app = Flask(__name__)
PORT = int(os.environ.get("PORT", "8080"))


def _build():
    d = stats.load()
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    target = stats.DAILY_TARGET
    day = d["daily"].get(today, {"ok": 0, "fail": 0})

    # status ATIVO se votou nos ultimos 10 min
    alive = False
    if d.get("last_vote_ts"):
        try:
            last = datetime.datetime.strptime(d["last_vote_ts"], "%Y-%m-%d %H:%M:%S")
            alive = (datetime.datetime.now() - last).total_seconds() < 600
        except Exception:
            alive = False

    recent = []
    for k in sorted(d["daily"].keys(), reverse=True)[:7]:
        recent.append({"date": k, "ok": d["daily"][k].get("ok", 0), "fail": d["daily"][k].get("fail", 0)})

    return {
        "today": today,
        "target": target,
        "today_ok": day.get("ok", 0),
        "today_fail": day.get("fail", 0),
        "all_time_ok": d.get("all_time_ok", 0),
        "all_time_fail": d.get("all_time_fail", 0),
        "last_vote_ts": d.get("last_vote_ts"),
        "last_update": d.get("last_update"),
        "alive": alive,
        "recent": recent,
    }


@app.route("/api")
def api():
    return jsonify(_build())


@app.route("/")
def index():
    return PAGE


PAGE = """<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>キボウ — Penguin Votes</title>
<style>
  :root{--bg:#0b0f14;--card:#121922;--line:#1f2b38;--ink:#e8eef5;--mut:#7d8ea0;--ok:#35d07f;--warn:#f0a020;--bad:#ef4444;--accent:#4ea1ff}
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;padding:24px;max-width:860px;margin:0 auto}
  h1{font-size:18px;font-weight:600;letter-spacing:.3px;margin-bottom:2px}
  .sub{color:var(--mut);font-size:13px;margin-bottom:22px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px}
  .big .n{font-size:52px;font-weight:700;line-height:1}
  .big .t{color:var(--mut);font-size:13px;margin-bottom:10px}
  .bar{height:12px;background:#0a1017;border:1px solid var(--line);border-radius:999px;overflow:hidden;margin-top:14px}
  .fill{height:100%;background:linear-gradient(90deg,#2b7fff,#35d07f);transition:width .5s}
  .pct{color:var(--mut);font-size:13px;margin-top:8px}
  .k{color:var(--mut);font-size:13px}
  .v{font-size:28px;font-weight:700}
  .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;vertical-align:middle}
  .on{background:var(--ok);box-shadow:0 0 10px var(--ok)}
  .off{background:var(--bad);box-shadow:0 0 10px var(--bad)}
  table{width:100%;border-collapse:collapse;margin-top:6px}
  td,th{text-align:left;padding:7px 4px;border-bottom:1px solid var(--line);font-size:13px}
  th{color:var(--mut);font-weight:500}
  .full{grid-column:1/3}
  .foot{color:var(--mut);font-size:12px;margin-top:18px;text-align:center}
  @media(max-width:620px){.grid{grid-template-columns:1fr}.full{grid-column:1}}
</style>
</head>
<body>
  <h1>キボウ — Penguin Name Votes</h1>
  <div class="sub">painel ao vivo · atualiza sozinho a cada 5s</div>
  <div class="grid">
    <div class="card big full">
      <div class="t">HOJE (<span id="today"></span>)</div>
      <div><span class="n" id="today_ok">—</span> <span style="color:var(--mut);font-size:22px">/ <span id="target"></span></span></div>
      <div class="bar"><div class="fill" id="fill" style="width:0%"></div></div>
      <div class="pct"><span id="pct">0</span>% da meta do dia · <span id="status"></span></div>
    </div>
    <div class="card"><div class="k">Total de sempre</div><div class="v" id="all_ok">—</div></div>
    <div class="card"><div class="k">Falhas hoje</div><div class="v" id="today_fail">—</div></div>
    <div class="card full">
      <div class="k" style="margin-bottom:6px">Últimos dias</div>
      <table><thead><tr><th>Dia</th><th>Enviados</th><th>Falhas</th></tr></thead>
      <tbody id="recent"></tbody></table>
    </div>
  </div>
  <div class="foot" id="foot"></div>
<script>
async function tick(){
  try{
    const r = await fetch('/api',{cache:'no-store'}); const d = await r.json();
    document.getElementById('today').textContent = d.today;
    document.getElementById('target').textContent = d.target;
    document.getElementById('today_ok').textContent = d.today_ok;
    document.getElementById('today_fail').textContent = d.today_fail;
    document.getElementById('all_ok').textContent = d.all_time_ok.toLocaleString();
    const pct = Math.min(100, Math.round(100*d.today_ok/d.target));
    document.getElementById('fill').style.width = pct+'%';
    document.getElementById('pct').textContent = pct;
    const s = document.getElementById('status');
    s.innerHTML = d.alive
      ? '<span class="dot on"></span>ATIVO'
      : '<span class="dot off"></span>PARADO';
    const tb = document.getElementById('recent'); tb.innerHTML='';
    d.recent.forEach(x=>{
      const tr=document.createElement('tr');
      tr.innerHTML=`<td>${x.date}</td><td>${x.ok}</td><td>${x.fail}</td>`;
      tb.appendChild(tr);
    });
    document.getElementById('foot').textContent =
      'último voto: '+(d.last_vote_ts||'—')+'  ·  atualizado: '+(d.last_update||'—');
  }catch(e){ document.getElementById('foot').textContent='sem conexão com o estado…'; }
}
tick(); setInterval(tick, 5000);
</script>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)

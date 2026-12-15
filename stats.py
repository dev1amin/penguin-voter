"""
[RK47] Estado compartilhado do penguin voter.
Fonte da verdade pro painel: contagem do dia (00->00) + total de sempre.
Escrito pelo bot, lido pelo dashboard. Escrita atomica (os.replace).
"""
import os
import json
import datetime
import tempfile

STATS_FILE   = os.environ.get("STATS_FILE", "stats.json")
DAILY_TARGET = int(os.environ.get("DAILY_TARGET", "1000"))
# Offset fixo do fuso (Brasil = -3, sem horario de verao). Configuravel via UTC_OFFSET.
UTC_OFFSET   = float(os.environ.get("UTC_OFFSET", "-3"))
_TZ          = datetime.timezone(datetime.timedelta(hours=UTC_OFFSET))


def now_local():
    """Hora no fuso configurado (naive, ja no fuso) — corte 00->00 confiavel."""
    return datetime.datetime.now(_TZ).replace(tzinfo=None)


def _today():
    return now_local().strftime("%Y-%m-%d")


def _now_iso():
    return now_local().strftime("%Y-%m-%d %H:%M:%S")


def load():
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        d = {}
    d.setdefault("all_time_ok", 0)
    d.setdefault("all_time_fail", 0)
    d.setdefault("daily", {})          # { "YYYY-MM-DD": {"ok": N, "fail": N} }
    d.setdefault("last_vote_ts", None)
    d.setdefault("last_update", None)
    d.setdefault("started_at", _now_iso())
    return d


def _save(d):
    d["last_update"] = _now_iso()
    dir_ = os.path.dirname(os.path.abspath(STATS_FILE)) or "."
    os.makedirs(dir_, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dir_, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATS_FILE)
    except Exception:
        try:
            os.unlink(tmp)
        except Exception:
            pass
        raise


def record(ok):
    """Registra 1 submissao (ok=True sucesso, False falha)."""
    d = load()
    today = _today()
    day = d["daily"].setdefault(today, {"ok": 0, "fail": 0})
    if ok:
        day["ok"] += 1
        d["all_time_ok"] += 1
        d["last_vote_ts"] = _now_iso()
    else:
        day["fail"] += 1
        d["all_time_fail"] += 1
    _save(d)
    return day["ok"]


def today_ok():
    return load()["daily"].get(_today(), {}).get("ok", 0)

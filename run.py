"""
[RK47] Entrypoint do container: sobe o bot (com auto-restart) + o painel web juntos.
- Se o bot cair dentro do container, reinicia sozinho em 10s.
- O painel fica sempre no ar na porta PORT.
"""
import os
import sys
import time
import threading
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [RUN] %(message)s")

WORKERS = max(1, int(os.environ.get("WORKERS", "1")))


def run_bot(wid):
    while True:
        logging.info(f"iniciando worker #{wid} (fill_penguin_form.py)...")
        try:
            env = {**os.environ, "WORKER_ID": str(wid)}
            p = subprocess.Popen([sys.executable, "-u", "fill_penguin_form.py"], env=env)
            p.wait()
            logging.warning(f"worker #{wid} encerrou (code {p.returncode}); reiniciando em 10s")
        except Exception as e:
            logging.error(f"erro no worker #{wid}: {e}; tento de novo em 10s")
        time.sleep(10)


if __name__ == "__main__":
    logging.info(f"subindo {WORKERS} worker(s) em paralelo")
    for i in range(WORKERS):
        threading.Thread(target=run_bot, args=(i,), daemon=True).start()
        time.sleep(4)  # escalona o arranque pra nao baterem juntos no form

    from dashboard import app
    port = int(os.environ.get("PORT", "8080"))
    try:
        from waitress import serve
        logging.info(f"painel no ar em :{port}")
        serve(app, host="0.0.0.0", port=port)
    except ImportError:
        app.run(host="0.0.0.0", port=port)

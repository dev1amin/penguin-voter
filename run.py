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


def run_bot():
    while True:
        logging.info("iniciando o bot (fill_penguin_form.py)...")
        try:
            p = subprocess.Popen([sys.executable, "-u", "fill_penguin_form.py"])
            p.wait()
            logging.warning(f"bot encerrou (code {p.returncode}); reiniciando em 10s")
        except Exception as e:
            logging.error(f"erro ao rodar o bot: {e}; tento de novo em 10s")
        time.sleep(10)


if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()

    from dashboard import app
    port = int(os.environ.get("PORT", "8080"))
    try:
        from waitress import serve
        logging.info(f"painel no ar em :{port}")
        serve(app, host="0.0.0.0", port=port)
    except ImportError:
        app.run(host="0.0.0.0", port=port)

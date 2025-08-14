import logging, requests, os
from logging.handlers import RotatingFileHandler

class Alerter:
    def __init__(self, log_file: str, webhook_url: str="", tg_token: str="", tg_chat: str=""):
        self.webhook_url = webhook_url
        self.tg_token = tg_token
        self.tg_chat = tg_chat

        self.logger = logging.getLogger("tripwire")
        self.logger.setLevel(logging.INFO)
        handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=3)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        handler.setFormatter(fmt)
        self.logger.addHandler(handler)

    def log(self, level: str, msg: str, extra=None):
        line = f"{msg} | extra={extra}" if extra else msg
        getattr(self.logger, level.lower())(line)
        print(f"[{level}] {line}")

    def webhook(self, text: str):
        if not self.webhook_url: return
        try:
            requests.post(self.webhook_url, json={"text": text}, timeout=5)
        except Exception as e:
            self.log("warning", f"Webhook failed: {e}")

    def telegram(self, text: str):
        if not (self.tg_token and self.tg_chat): return
        try:
            url = f"https://api.telegram.org/bot{self.tg_token}/sendMessage"
            requests.post(url, json={"chat_id": self.tg_chat, "text": text}, timeout=5)
        except Exception as e:
            self.log("warning", f"Telegram failed: {e}")

    def alert(self, title: str, body: str):
        msg = f"{title}\n{body}"
        self.log("info", msg)
        self.webhook(msg)
        self.telegram(msg)

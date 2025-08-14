import yaml, time, os, platform, subprocess
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from .utils import sha256_file, load_json
from .alert import Alerter
from .rules import should_ignore

class Handler(FileSystemEventHandler):
    def __init__(self, state, cfg, alerter):
        super().__init__()
        self.state = state
        self.cfg = cfg
        self.alerter = alerter
        self.by_path = {h["path"]: h for h in state.get("honeydocs", [])}
        self.ignore = cfg["rules"]["ignore_process_names"]

    def _process_snapshot(self):
        sys = platform.system()
        try:
            if sys == "Windows":
                out = subprocess.check_output(["wmic","process","get","name,processid"], timeout=3)
                return out.decode(errors="ignore")[:2000]
            else:
                out = subprocess.check_output(["ps","aux"], timeout=3)
                return out.decode(errors="ignore")[:2000]
        except Exception:
            return "(snapshot unavailable)"

    def on_any_event(self, event):
        path = getattr(event, "src_path", None)
        if not path: return
        if path not in self.by_path: return

        if should_ignore(event, self.ignore): return

        h = self.by_path[path]
        ev = event.event_type.upper()
        integrity = "OK"
        try:
            digest = sha256_file(Path(path))
            if digest != h["sha256"]:
                integrity = "MODIFIED"
        except Exception:
            integrity = "UNREADABLE"

        snapshot = self._process_snapshot() if self.cfg["alerts"]["include_process_snapshot"] else "(disabled)"
        title = f"TRIPWIRE: {ev} on honeydoc"
        body = (
            f"path: {path}\n"
            f"token: {h['token']}\n"
            f"integrity: {integrity}\n"
            f"os: {platform.platform()}\n"
            f"processes:\n{snapshot}"
        )
        self.alerter.alert(title, body)

def run_monitor(config_path: Path, state_path: Path):
    cfg = yaml.safe_load(open(config_path, "r", encoding="utf-8"))
    al = Alerter(
        log_file=cfg["alerts"]["log_file"],
        webhook_url=cfg["alerts"]["webhook_url"],
        tg_token=cfg["alerts"]["telegram_bot_token"],
        tg_chat=cfg["alerts"]["telegram_chat_id"]
    )

    state = load_json(state_path, {"honeydocs":[]})
    handler = Handler(state, cfg, al)

    observer = Observer()
    for t in cfg["targets"]:
        p = Path(t["path"]).resolve()
        p.mkdir(parents=True, exist_ok=True)
        observer.schedule(handler, str(p), recursive=bool(cfg["monitor"]["recursive"]))

    observer.start()
    al.log("info", "Tripwire monitor started")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

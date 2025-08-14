import hashlib, os, json, time, uuid
from pathlib import Path

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def save_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_json(path: Path, default: dict):
    if not path.exists(): return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def new_token(prefix: str, n: int) -> str:
    base = uuid.uuid4().hex.upper()
    return f"{prefix}{base[:n]}"

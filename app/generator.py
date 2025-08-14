from pathlib import Path
import random, string, yaml
from .utils import new_token, sha256_file, save_json

DOC_TEMPLATES = {
    ".txt": "Kontrak Perjanjian\n\nNomor: {token}\n\nRahasial—Jangan dibagikan tanpa izin.",
    ".docx": "Nomor Rekening Sementara: {token}\nCatatan: dokumen ini bersifat CONFIDENTIAL.",
    ".pdf": "Dokumen Internal ID: {token}\nPengungkapan tanpa otorisasi dilarang."
}

def random_name():
    prefixes = ["Invoice", "Payroll", "ClientList", "Q4_Report", "Account"]
    suffix = "".join(random.choices(string.digits, k=4))
    return f"{random.choice(prefixes)}_{suffix}"

def create_honeydoc(folder: Path, token_prefix: str, token_len: int, ext: str):
    folder.mkdir(parents=True, exist_ok=True)
    token = new_token(token_prefix, token_len)
    name = f"{random_name()}{ext}"
    path = folder / name
    content = DOC_TEMPLATES.get(ext, DOC_TEMPLATES[".txt"]).format(token=token)

    if ext == ".txt":
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    digest = sha256_file(path)
    meta = {"path": str(path.resolve()), "token": token, "sha256": digest, "ext": ext}
    return path, meta

def generate(config_path: Path, state_path: Path):
    cfg = yaml.safe_load(open(config_path, "r", encoding="utf-8"))
    metas = []
    for t in cfg["targets"]:
        folder = Path(t["path"])
        exts = t.get("patterns", ["*.txt"])
        count = int(t.get("count", 3))
        # pilih ekstensi dari patterns
        choices = []
        for pat in exts:
            if pat.endswith(".txt"): choices.append(".txt")
            elif pat.endswith(".pdf"): choices.append(".pdf")
            elif pat.endswith(".docx"): choices.append(".docx")
        if not choices: choices = [".txt"]
        for _ in range(count):
            ext = random.choice(choices)
            path, meta = create_honeydoc(
                folder,
                cfg["tokens"]["prefix"],
                int(cfg["tokens"]["length"]),
                ext
            )
            metas.append(meta)
    save_json(state_path, {"honeydocs": metas})
    return metas

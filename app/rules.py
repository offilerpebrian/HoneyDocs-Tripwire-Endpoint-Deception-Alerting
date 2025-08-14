from pathlib import Path

def should_ignore(event, ignore_process_names):
    proc = getattr(event, "process_name", None)
    if proc and proc in set(ignore_process_names):
        return True
    p = Path(event.src_path)
    if p.name.startswith("."):  # hidden
        return True
    return False

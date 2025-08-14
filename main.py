import argparse
from pathlib import Path
from app.generator import generate
from app.monitor import run_monitor

def main():
    parser = argparse.ArgumentParser(prog="honeydocs-tripwire")
    parser.add_argument("cmd", choices=["gen","monitor","revoke"])
    parser.add_argument("--config", default="app/config.yaml")
    parser.add_argument("--state", default=".state/honeydocs.json")
    args = parser.parse_args()

    if args.cmd == "gen":
        metas = generate(Path(args.config), Path(args.state))
        print(f"Generated {len(metas)} honeydocs.")
        for m in metas:
            print(m["path"], m["token"], m["sha256"][:8])
    elif args.cmd == "monitor":
        run_monitor(Path(args.config), Path(args.state))
    elif args.cmd == "revoke":
        state_path = Path(args.state)
        if state_path.exists():
            state_path.unlink()
            print("Revoked state; remember to delete honeydocs manually if needed.")
        else:
            print("No state to revoke.")

if __name__ == "__main__":
    main()

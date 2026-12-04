from pathlib import Path
import argparse

from pulse_watch.runner import run_from_file


def main() -> int:
    parser = argparse.ArgumentParser(prog="pulse-watch")
    parser.add_argument("--config", type=Path, default=Path("config.example.yaml"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    items = run_from_file(args.config, dry_run=args.dry_run)
    print(f"{len(items)} yeni eşleşen içerik bulundu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

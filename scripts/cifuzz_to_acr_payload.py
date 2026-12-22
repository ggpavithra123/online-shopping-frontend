import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert CIFuzz crash artifacts into acr_payload.json")
    parser.add_argument("--artifacts-dir", default="out/artifacts", help="Directory containing CIFuzz artifacts")
    parser.add_argument("--repo", default="ggpavithra123/online-shopping-frontend", help="Target GitHub repository")
    parser.add_argument("--output", default="acr_payload.json", help="Output payload path")
    args = parser.parse_args()

    artifacts_path = Path(args.artifacts_dir)
    targets = []

    if artifacts_path.exists():
        crash_files = sorted(
            p for p in artifacts_path.rglob("*") if p.is_file() and ("crash" in p.name or "testcase" in p.name)
        )
        for idx, crash in enumerate(crash_files, start=1):
            snippet = crash.read_bytes()[:256].decode("utf-8", errors="replace")
            target_file = "src/utils/cartMath.js" if "query" not in crash.name else "src/utils/cartMath.js"
            targets.append(
                {
                    "bugId": f"FUZZ-{idx:02d}",
                    "file": target_file,
                    "problemStatement": (
                        f"CIFuzz reproduced crash in {crash.name}. "
                        f"Minimize and fix invariant violation. Sample input: {snippet!r}"
                    ),
                    "stage": "localize -> patch -> verify",
                }
            )

    payload = {"repo": args.repo, "targets": targets}
    Path(args.output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {len(targets)} target(s) to {args.output}")


if __name__ == "__main__":
    main()

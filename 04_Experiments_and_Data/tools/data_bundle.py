"""Frozen data bundle: move the git-ignored data of one snapshot between machines, byte for byte.

    python tools/data_bundle.py pack [--with-vintage] [--out dist]
    python tools/data_bundle.py restore Datasets/bundles/pir-data-2026-11-02-v1.0.0.zip

The repository holds code, configuration and tracked reports; the raw Comtrade responses and the built parquet
files are git-ignored (~700 MB). `pack` zips them with a manifest of SHA-256 checksums; `restore` checks the
archive and every member before writing, never overwrites a file whose content differs, and refuses paths outside
Datasets/. Afterwards run `python run.py verify_data`.

Contents: Datasets/raw/un_comtrade/<snapshot_id>/, Datasets/raw/{oil_prices,gpr,fx,macroeconomic,reference}/,
Datasets/processed/, Datasets/analytical/, Datasets/research/*.parquet, Datasets/modeling/*.parquet (v1.0 run and the named
sensitivities). --with-vintage adds the second Comtrade snapshot (settings vintage.snapshot_id).

Redistribution: UN Comtrade data are subject to its terms of use. Check them before publishing the bundle
publicly; sharing it with the examination committee for reproduction is the intended use.
"""
import argparse
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Utils.config import load_settings  # noqa: E402

MANIFEST = "BUNDLE_MANIFEST.json"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def members(settings, with_vintage):
    data = ROOT / "Datasets"
    roots = [data / "raw" / "un_comtrade" / settings["snapshot_id"]]
    if with_vintage:
        roots.append(data / "raw" / "un_comtrade" / settings["vintage"]["snapshot_id"])
    roots += [data / "raw" / d for d in ("oil_prices", "gpr", "fx", "macroeconomic", "reference")]
    roots += [data / "processed", data / "analytical", data / "modeling"]
    files = [p for r in roots if r.exists() for p in sorted(r.rglob("*")) if p.is_file()]
    files += sorted((data / "research").glob("*.parquet"))
    return files


def pack(args):
    settings = load_settings()
    version = json.loads((ROOT / "Datasets" / "research" / "VERSION.json").read_text(encoding="utf-8"))
    if version["comtrade_snapshot"] != settings["snapshot_id"]:
        sys.exit(f"VERSION.json snapshot {version['comtrade_snapshot']} != settings snapshot_id {settings['snapshot_id']}; refusing to mix snapshots")
    files = members(settings, args.with_vintage)
    out_dir = ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"pir-data-{settings['snapshot_id']}-v{version['dataset_version']}{'-with-vintage' if args.with_vintage else ''}.zip"
    target = out_dir / name
    manifest = {"snapshot_id": settings["snapshot_id"], "dataset_version": version["dataset_version"],
                "rules_version": settings["modeling"]["rules_version"], "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "files": {}}
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for i, p in enumerate(files, 1):
            rel = p.relative_to(ROOT).as_posix()
            manifest["files"][rel] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
            z.write(p, rel)
            if i % 500 == 0:
                print(f"  {i}/{len(files)}")
        z.writestr(MANIFEST, json.dumps(manifest, indent=1))
    digest = sha256_file(target)
    (out_dir / (name + ".sha256")).write_text(f"{digest}  {name}\n", encoding="utf-8", newline="\n")
    size = sum(m["bytes"] for m in manifest["files"].values())
    print(f"wrote {target.relative_to(ROOT)}: {len(files)} files, {size / 1e6:.0f} MB uncompressed, "
          f"{target.stat().st_size / 1e6:.0f} MB zipped\nsha256 {digest}")


def restore(args):
    archive = Path(args.archive).resolve()
    side = archive.with_name(archive.name + ".sha256")
    expected = args.sha256 or (side.read_text(encoding="utf-8").split()[0] if side.exists() else None)
    if expected:
        if sha256_file(archive) != expected:
            sys.exit(f"archive checksum mismatch: {archive.name} does not match {expected}")
        print("archive checksum ok")
    else:
        print("warning: no .sha256 next to the archive and no --sha256 given; archive checksum not checked")
    with zipfile.ZipFile(archive) as z:
        manifest = json.loads(z.read(MANIFEST))
        settings = load_settings()
        if manifest["snapshot_id"] != settings["snapshot_id"]:
            sys.exit(f"bundle snapshot {manifest['snapshot_id']} != settings snapshot_id {settings['snapshot_id']}; refusing to mix snapshots")
        written = same = 0
        conflicts = []
        for rel, meta in manifest["files"].items():
            if rel.startswith("/") or ".." in Path(rel).parts or not rel.startswith(("Datasets/", "data/")):
                sys.exit(f"unsafe path in bundle: {rel}")
            body = z.read(rel)
            if sha256_bytes(body) != meta["sha256"]:
                sys.exit(f"member checksum mismatch: {rel}")
            # bundles packed before the 2026-12-06 layout change store data/...; it now lives in Datasets/
            dest = ROOT / ("Datasets/" + rel[len("data/"):] if rel.startswith("data/") else rel)
            if dest.exists():
                if sha256_file(dest) == meta["sha256"]:
                    same += 1
                else:
                    conflicts.append(rel)
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
            written += 1
    print(f"restored {written} files, {same} already present and identical, {len(conflicts)} conflicts")
    for c in conflicts[:20]:
        print(f"  conflict (kept the local file, it differs from the bundle): {c}")
    print("next: python run.py verify_data")
    return 1 if conflicts else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack")
    p.add_argument("--out", default="Datasets/bundles")
    p.add_argument("--with-vintage", action="store_true")
    r = sub.add_parser("restore")
    r.add_argument("archive")
    r.add_argument("--sha256", help="expected SHA-256 of the archive (default: the .sha256 file next to it)")
    args = ap.parse_args()
    return pack(args) if args.cmd == "pack" else restore(args)


if __name__ == "__main__":
    sys.exit(main() or 0)

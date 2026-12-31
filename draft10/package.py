"""Reproducible, offline package with only projected data and study dependencies."""

import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from specbench.package import SUPPORT

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "draft10"


def inputs():
    yield from (BASE / f for f in SUPPORT)
    for pattern in (
        "specbench/*.py",
        "specbench/*.inc",
        "specbench/*.lean",
        "specbench/*.md",
        "specbench/dojo*.json",
        "specbench/data/*.json*",
        "specbench/licenses/*.txt",
        "specbench/proofs/contract.json",
        "specbench/results/predictions.csv",
        "specbench/results/timing-predictions.csv",
        "specbench/results/history/*/*-adaptive.json",
        "specbench/timing/history/*/*-responsive.json",
        "draft10/*.py",
        "draft10/*.lean",
        "draft10/*.md",
        "draft10/requirements.txt",
        "draft10/report.pdf",
        "draft10/explorer.in",
        "draft10/explorer.html",
        "draft10/replay.sh",
        "draft10/responses/*/*.json",
        "draft10/records/*/*.json",
        "draft10/plans/*/*.json",
        "draft10/results/*.json*",
        "draft10/results/*.csv",
    ):
        yield from BASE.glob(pattern)


def main():
    if len(list((OUT / "records").glob("*/*.json"))) != 40:
        raise ValueError("incomplete monitor grid")
    files = {}
    for path in sorted(inputs()):
        if (
            path.is_symlink()
            or not path.is_file()
            or not path.resolve().is_relative_to(BASE)
        ):
            raise ValueError(path)
        key = path.relative_to(BASE).as_posix()
        data = path.read_bytes()
        if b"Bearer " + b"sk-" in data or b"BEGIN " + b"PRIVATE KEY" in data:
            raise ValueError("unexpected credential marker")
        files[key] = data
    for name in (
        "report.pdf",
        "RESULTS.md",
        "results/validation.json",
        "results/bridge.json",
    ):
        if "draft10/" + name not in files:
            raise ValueError("missing " + name)
    files["draft10/SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
    ).encode()
    with ZipFile(OUT / "offline.zip", "w") as archive:
        for name, data in files.items():
            archive.writestr(
                ZipInfo(name), data, compress_type=ZIP_DEFLATED, compresslevel=7
            )
    print(len(files), "files", (OUT / "offline.zip").stat().st_size, "bytes")


if __name__ == "__main__":
    main()

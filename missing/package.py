"""Bundle only the offline experiment sources, data and proof artifacts."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

def main():
    files=[Path("quota-lean/lean-toolchain")]
    for directory,suffixes in [("missing",{".py",".sh",".md"}),("results/missing",{".lean",".json",".jsonl"})]:
        files.extend(p for p in Path(directory).rglob("*") if p.is_file() and p.suffix in suffixes)
    files.sort()
    archive=Path("report/missing-state-reproduction.zip")
    with ZipFile(archive,"w",compression=ZIP_DEFLATED) as z:
        for path in files:
            z.write(path)
        z.writestr("SHA256SUMS","".join(f"{sha256(p.read_bytes()).hexdigest()}  {p}\n" for p in files))
    with ZipFile(archive) as z:
        assert z.testzip() is None
    print(len(files),archive)
if __name__=="__main__":
    main()

"""Exercise the proposed checkpoint in temporary directories with Git conversions."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import restore as r


def run(tree, *options, failure=None):
    command = [sys.executable, "-B", "-O", str(tree / r.V2 / "reproducibility/restore.py"), *options]
    result = subprocess.run(command, capture_output=True, text=True, cwd=tree)
    if failure:
        r.require(result.returncode != 0 and failure in result.stderr, result.stderr or result.stdout)
        print("Rejected:", failure, flush=True)
    else:
        r.require(result.returncode == 0, result.stderr)
        print(result.stdout.strip(), flush=True)
    return result.stdout


def export_v1(tree, crlf, records):
    cmd = ["git", "-c", "core.autocrlf=" + crlf, "archive", "--format=zip",
           "HEAD", "--", ".", ":(exclude)Benchmark_V2"]
    raw = subprocess.check_output(cmd, cwd=r.ROOT)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for name in records:
            path = tree / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(archive.read(name))


def freeze(tree):
    subprocess.run([sys.executable, "-B", "-O", "qa5b/resolution/freeze.py"],
                   cwd=tree / r.V2, check=True)
    r.require(r.sha((tree / r.FREEZE).read_bytes()) == r.APPROVED, "freeze changed")


def main():
    data = r.collect(r.ROOT)
    records = json.loads(data[r.V2 + "v1_manifest.json"])["files"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "checkout"
        out = Path(tmp) / "reconstructed"
        for name, content in data.items():
            if name.startswith(r.V2):
                file = work / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(content)
        for conversion in ("false", "true"):
            export_v1(work, conversion, records)
            before = {k: r.sha((work / k).read_bytes()) for k in data}
            needed = sum(before[k] != v["sha256"] for k, v in records.items())
            print("core.autocrlf", conversion, "expected conversions", needed, flush=True)
            r.require(needed == 203 if conversion == "false" else needed > 0, "conversion fixture")
            r.require(f"{needed} EOL restorations needed" in run(work), "dry run")
            run(work, "--exact", failure="historical bytes required")
            run(work, "--output", out)
            r.require(all(before[k] == r.sha((work / k).read_bytes()) for k in data), "input changed")
            run(out, "--exact")
            freeze(out)
        for k in records:
            (work / k).write_bytes(data[k])
        print("Mixed historical working file representations", flush=True)
        run(work, "--exact")
        freeze(work)
        stamps = {k: (out / k).stat().st_mtime_ns for k in data}
        run(work, "--output", out)
        r.require(all((out / k).stat().st_mtime_ns == v for k, v in stamps.items()), "output rewritten")
        source = "ProjectCLG/src/childagenteval_research/actions.py"
        for name, change, error in [
            (source, data[source] + b"# modified\n", "non-EOL change"),
            (source, None, "actions.py"),
            (source, b"\0broken", "binary mismatch"),
            (r.V2 + "world.py", b"# modified", "checkpoint mismatch"),
            (r.FREEZE, b"{}", "unapproved freeze manifest"),
        ]:
            file = work / name
            if change is None:
                file.unlink()
            else:
                file.write_bytes(change)
            invalid = Path(tmp) / "invalid"
            run(work, "--output", invalid, failure=error)
            r.require(not invalid.exists(), "unexpected partial copy")
            r.require(not file.exists() if change is None else file.read_bytes() == change, "mutated input")
            file.write_bytes(data[name])
        (out / source).write_bytes(b"local edit")
        run(work, "--output", out, failure="existing output differs")
        r.require((out / source).read_bytes() == b"local edit", "destination overwritten")
        run(work, "--output", work / "nested", failure="separate destination")
    print("PASS: temporary reconstruction, freeze, idempotence and negative controls")


if __name__ == "__main__":
    main()


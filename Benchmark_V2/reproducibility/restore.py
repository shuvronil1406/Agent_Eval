"""Read-only by default. Reproduce an exact, detached scientific checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
V2 = "Benchmark_V2/"
INDEX = V2 + "reproducibility/CHECKPOINT.sha256"
FREEZE = V2 + "BENCHMARK_FREEZE_MANIFEST.json"
APPROVED = "18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, name):
    path = root / name
    # No symlinks, Windows junctions, devices or pipes in the input tree.
    for part in path.relative_to(root).parts:
        require(part not in (".", "..") and ":" not in part, name)
    node = root
    for component in Path(name).parts:
        node /= component
        info = node.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"linked path: {node}")
    require(stat.S_ISREG(info.st_mode), f"not a regular file: {name}")
    return path.read_bytes()


def historical(raw, canonical, expected, name):
    # Only consider newline translations. A matching working digest alone
    # cannot authorize a file whose Git representation does not also match.
    blob = raw
    if sha(blob) != canonical:
        require(b"\0" not in raw, f"binary mismatch: {name}")
        blob = raw.replace(b"\r\n", b"\n")
    require(sha(blob) == canonical, f"non-EOL change: {name}")
    header = f"blob {len(blob)}\0".encode()
    require(hashlib.sha1(header + blob).hexdigest() == expected["blob"], f"Git ID: {name}")
    result = blob
    if sha(result) != expected["sha256"]:
        result = blob.replace(b"\n", b"\r\n")
    require(sha(result) == expected["sha256"], f"working digest: {name}")
    return result


def collect(root, exact=False, verbose=False):
    evidence = read(root, FREEZE)
    require(sha(evidence) == APPROVED, "unapproved freeze manifest")
    freeze = json.loads(evidence)
    index = read(root, INDEX)
    data = {INDEX: index}
    for line in index.decode("utf8").splitlines():
        digest, name = line.split("  ", 1)
        require(name.startswith(V2) and "\\" not in name and ".." not in name.split("/")
                and name not in data, f"invalid inventory path: {name}")
        data[name] = read(root, name)
        require(sha(data[name]) == digest, f"checkpoint mismatch: {name}")
    require(data[FREEZE] == evidence, "freeze inventory")
    for name, digest in freeze["evidence_sha256"].items():
        require(sha(data[V2 + name]) == digest, f"freeze evidence: {name}")
    records = json.loads(data[V2 + "v1_manifest.json"])["files"]
    canonical = json.loads(data[V2 + "remediation/git_hashes.json"])
    require(len(records) == 401 and records.keys() == canonical.keys(), "historical coverage")
    if (root / ".git").exists():
        tree = subprocess.check_output(["git", "ls-tree", "-rz", "HEAD"], cwd=root)
        ids = {}
        for entry in tree.rstrip(b"\0").split(b"\0"):
            meta, path = entry.split(b"\t", 1)
            ids[path.decode("utf8")] = meta.split()[2].decode()
        require(all(ids.get(k) == r["blob"] for k, r in records.items()), "HEAD blob mismatch")
    changed = []
    for name, record in records.items():
        raw = read(root, name)
        data[name] = historical(raw, canonical[name], record, name)
        if data[name] != raw:
            changed.append(name)
            if verbose:
                print(f"{name}  input={sha(raw)} git={canonical[name]} historical={record['sha256']}")
    require(len(freeze["guard_dependencies"]) == 8, "guard coverage")
    for name, digest in freeze["guard_dependencies"].items():
        require(sha(data[name]) == digest, f"guard dependency: {name}")
    print(f"{len(data)} files, 401 canonical blobs, {401-len(changed)} exact V1 inputs, "
          f"{len(changed)} EOL restorations needed, 8 verified target guard dependencies")
    require(not exact or not changed, "historical bytes required")
    return data


def export(data, destination):
    require(not os.path.lexists(destination) or not destination.is_symlink(), "linked destination")
    dest = destination.resolve()
    require(not dest.is_relative_to(ROOT) and not ROOT.is_relative_to(dest),
            "choose a separate destination outside the checkout")
    if dest.exists():
        require(dest.is_dir(), "destination is not a directory")
        require(all(read(dest, k) == v for k, v in data.items()),
                "existing output differs, refusing to overwrite")
        require({p.relative_to(dest).as_posix() for p in dest.rglob("*") if not p.is_dir()}
                == set(data), "unexpected files in destination")
        print("Existing output verified without changes")
        return
    dest.mkdir()
    for name, content in data.items():
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)
    require(collect(dest, exact=True) == data, "output mismatch")
    print("Verified detached output:", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path, help="create a new independent tree outside the repository")
    mode.add_argument("--exact", action="store_true", help="fail on any required restoration")
    parser.add_argument("--verbose", action="store_true", help="list line-ending differences and hashes")
    args = parser.parse_args()
    data = collect(ROOT, args.exact, args.verbose)
    if args.output is not None:
        export(data, args.output)
    else:
        print("Read-only check complete. No files written.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Verification failed: {error}")


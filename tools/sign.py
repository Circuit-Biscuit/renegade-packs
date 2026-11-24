"""Signs the packs that changed.

For each pack (a top-level folder), writes `manifest.json`: the pack's name, its version, and its
files with their sizes and SHA-256 hashes. The version is one past the last signed one when a file
was added, changed or removed; a pack with no change is left as it is. Then writes
`manifest.json.sig`, a detached Ed25519 signature over the manifest's exact bytes, with
`openssl pkeyutl`, and checks it against the public key when one is given.

    python3 tools/sign.py --key <private key PEM> [--check <public key PEM>] [--root <folder>]

The private key's path is an argument; the key itself is never printed. Python's standard library
and the openssl command only.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys

# Not part of a pack's signed files.
SKIP = {"manifest.json", "manifest.json.sig", "README.md"}
NOT_PACKS = {"tools"}


def pack_files(pack):
    files = []
    for name in sorted(os.listdir(pack)):
        path = os.path.join(pack, name)
        if name in SKIP or name.startswith(".") or not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read()
        digest = hashlib.sha256(data).hexdigest()
        files.append({"path": name, "size": len(data), "hash": f"sha256:{digest}"})
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--key", required=True, help="the private key, PEM")
    parser.add_argument("--check", help="the public key, PEM, to check each signature with")
    parser.add_argument("--root", default=".", help="the folder that holds the packs")
    args = parser.parse_args()
    for name in sorted(os.listdir(args.root)):
        pack = os.path.join(args.root, name)
        if not os.path.isdir(pack) or name.startswith(".") or name in NOT_PACKS:
            continue
        files = pack_files(pack)
        if not files:
            continue
        manifest_path = os.path.join(pack, "manifest.json")
        old = None
        if os.path.exists(manifest_path):
            with open(manifest_path, "rb") as f:
                old = json.load(f)
        if old and old.get("files") == files and os.path.exists(manifest_path + ".sig"):
            print(f"{name}: version {old['version']}, unchanged")
            continue
        version = (old["version"] if old else 0) + 1
        manifest = {"name": name, "version": version, "files": files}
        with open(manifest_path, "wb") as f:
            f.write(json.dumps(manifest, indent=2).encode() + b"\n")
        sign = ["openssl", "pkeyutl", "-sign", "-inkey", args.key, "-rawin"]
        subprocess.run(sign + ["-in", manifest_path, "-out", manifest_path + ".sig"], check=True)
        if args.check:
            verify = ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", args.check, "-rawin"]
            subprocess.run(
                verify + ["-in", manifest_path, "-sigfile", manifest_path + ".sig"],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        print(f"{name}: version {version}, signed")


if __name__ == "__main__":
    sys.exit(main())

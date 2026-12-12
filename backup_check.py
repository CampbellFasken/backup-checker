# Backup Checker
# Saves a SHA-256 hash of every file in a backup folder, then checks
# later if any file was changed, deleted or added.
#
# Usage:
#   python backup_check.py save  <backup folder>
#   python backup_check.py check <backup folder>

import hashlib
import json
import os
import sys


def get_hash(path):
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        sha.update(f.read())
    return sha.hexdigest()


def hash_folder(folder):
    hashes = {}
    for root, dirs, files in os.walk(folder):
        for name in files:
            full_path = os.path.join(root, name)
            rel_path = os.path.relpath(full_path, folder)
            hashes[rel_path] = get_hash(full_path)
    return hashes


def save(folder):
    hashes = hash_folder(folder)
    with open(os.path.join(folder, "hashes.json"), "w") as f:
        json.dump(hashes, f, indent=2)
    print("Saved hashes for", len(hashes), "files")


def check(folder):
    with open(os.path.join(folder, "hashes.json")) as f:
        old = json.load(f)
    new = hash_folder(folder)

    changed = [f for f in old if f in new and old[f] != new[f]]
    missing = [f for f in old if f not in new]
    added = [f for f in new if f not in old]

    print("Changed:", changed)
    print("Missing:", missing)
    print("New:", added)


if __name__ == "__main__":
    command = sys.argv[1]
    folder = sys.argv[2]
    if command == "save":
        save(folder)
    elif command == "check":
        check(folder)

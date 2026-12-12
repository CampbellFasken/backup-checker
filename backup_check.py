# Backup Checker
# Saves a SHA-256 hash of every file in a backup folder, then checks
# later if any file was changed, deleted or added, and looks for
# signs of ransomware.
#
# Usage:
#   python backup_check.py save  <backup folder>
#   python backup_check.py check <backup folder>

import hashlib
import json
import os
import sys

# hashes are saved here, outside the backup folder
HASH_FILE = "hashes.json"

# file endings and names that ransomware often leaves behind
RANSOMWARE_EXTENSIONS = [".locked", ".encrypted", ".crypt", ".lockbit", ".akira", ".daixin"]
RANSOM_NOTE_WORDS = ["decrypt", "ransom", "restore_files", "how_to_recover"]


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


def looks_like_ransomware(filename):
    name = filename.lower()
    for ext in RANSOMWARE_EXTENSIONS:
        if name.endswith(ext):
            return True
    for word in RANSOM_NOTE_WORDS:
        if word in name:
            return True
    return False


def save(folder):
    hashes = hash_folder(folder)
    with open(HASH_FILE, "w") as f:
        json.dump(hashes, f, indent=2)
    print("Saved hashes for", len(hashes), "files to", HASH_FILE)


def check(folder):
    if not os.path.exists(HASH_FILE):
        print("No", HASH_FILE, "found. Run 'save' first.")
        return

    with open(HASH_FILE) as f:
        old = json.load(f)
    new = hash_folder(folder)

    changed = [f for f in old if f in new and old[f] != new[f]]
    missing = [f for f in old if f not in new]
    added = [f for f in new if f not in old]
    suspicious = [f for f in new if looks_like_ransomware(f)]

    lines = []
    lines.append("Backup check for: " + folder)
    lines.append("Files checked: " + str(len(new)))
    lines.append("")
    for title, files in [("CHANGED", changed), ("MISSING", missing),
                         ("NEW", added), ("POSSIBLE RANSOMWARE", suspicious)]:
        lines.append(title + " (" + str(len(files)) + ")")
        for f in files:
            lines.append("  - " + f)
    lines.append("")
    if changed or missing or suspicious:
        lines.append("RESULT: FAILED - do not trust this backup")
    else:
        lines.append("RESULT: OK - backup matches the saved hashes")

    report = "\n".join(lines)
    print(report)
    with open("report.txt", "w") as f:
        f.write(report)
    print("\nReport saved to report.txt")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ["save", "check"]:
        print("Usage: python backup_check.py save|check <backup folder>")
        sys.exit(1)

    command = sys.argv[1]
    folder = sys.argv[2]
    if command == "save":
        save(folder)
    else:
        check(folder)

# Backup Checker

**What it is:** A small Python script for hospital IT staff that checks whether a backup folder can still be trusted.

**The challenge:** Ransomware attacks on hospitals often go after the backups too. If the backups are damaged and nobody notices, the hospital can't recover its files.

**What it does:**
- `save` stores a SHA-256 hash (a fingerprint) of every file in the backup folder.
- `check` compares the folder to the saved hashes and lists files that were changed, deleted or added.
- `check` also flags file names that ransomware leaves behind (like `.locked` files or ransom notes) and saves the results to `report.txt`.

**How to run it** (needs Python 3, nothing else to install):

```
python backup_check.py save sample_backup
python backup_check.py check sample_backup
```

To see it catch a problem, change or delete a file in `sample_backup`, or add a file called `README_DECRYPT.txt`, then run `check` again.

## Notes

- `sample_backup` only has fake test data.
- `hashes.json` is saved in the folder you run the script from, not inside the backup folder.
- On Windows, use `py` instead of `python` if `python` doesn't work.

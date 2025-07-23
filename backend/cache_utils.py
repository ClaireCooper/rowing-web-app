from glob import glob
import hashlib
import os.path
import re

from . import config


def hash_file(filepath: str) -> str:
    """Return a hash of the file contents.
    Modified from https://stackoverflow.com/a/44873382.
    """
    with open(filepath, "rb", buffering=0) as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def get_cached_hashes() -> set[str]:
    """Find hashes of the files currently in the cache."""
    shared_hashes = []
    for suffix in ["aperiodic", "periodic"]:
        candidate_filepaths = glob(os.path.join(config.UPLOAD_FOLDER, f"*_{suffix}.csv"))
        pattern = rf"^([0-9a-f]{{64}})_{suffix}\.csv$"
        candidate_matches = [
            re.match(pattern, os.path.basename(path)) for path in candidate_filepaths
        ]
        hashes = {match.group(1) for match in candidate_matches if match is not None}
        shared_hashes.append(hashes)
    return set.intersection(*shared_hashes)

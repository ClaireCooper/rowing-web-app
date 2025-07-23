import shutil
import tempfile
from unittest.mock import patch

from . import cache_utils


def test_hash_file_is_same_for_same_file(test_path: str):
    assert cache_utils.hash_file(test_path) == cache_utils.hash_file(test_path)


def test_hash_file_is_same_for_different_files_same_contents(test_path: str):
    _, temp_filepath = tempfile.mkstemp(".xlsx")
    shutil.copy2(test_path, temp_filepath)
    assert cache_utils.hash_file(test_path) == cache_utils.hash_file(temp_filepath)


def test_hash_file_is_different_for_different_files(test_path: str, extended_test_path: str):
    assert cache_utils.hash_file(test_path) != cache_utils.hash_file(extended_test_path)


def test_get_cached_hashes(cache_test_folder: str):
    expected_hashes = {"7" * 64, "8" * 64}
    with patch("backend.config.UPLOAD_FOLDER", cache_test_folder):
        cached_hashes = cache_utils.get_cached_hashes()
    assert expected_hashes == cached_hashes

import pytest

from .table import Table


@pytest.fixture
def empty_table() -> Table:
    return Table(filenames=["file1", "file2"], focus_name="5th 500m")

import hashlib
import tempfile
from pathlib import Path

import pytest

from binary_wheel_builder.api.wheel_sources.exceptions import ChecksumMismatchException
from binary_wheel_builder.api.wheel_sources.static import StaticLocalWheelSource

TEST_CONTENT = b"test"
TEST_DIGEST = hashlib.sha256(TEST_CONTENT).hexdigest()


@pytest.mark.parametrize(
    "checksum",
    [
        f"sha256:{TEST_DIGEST}",
        TEST_DIGEST,
    ],
)
def test_static_local_wheel_source_checksum_success(checksum: str):
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = StaticLocalWheelSource(Path(f.name), checksum=checksum)

        entries = source.generate_fileset(None)
        assert entries[0].path == Path(f.name).name
        assert entries[0].content == TEST_CONTENT


def test_static_local_wheel_source_checksum_mismatch():
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = StaticLocalWheelSource(Path(f.name), checksum="sha256:" + "0" * 64)

        with pytest.raises(ChecksumMismatchException):
            source.generate_fileset(None)


def test_static_local_wheel_source_without_checksum_is_backward_compatible():
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = StaticLocalWheelSource(Path(f.name))

        entries = source.generate_fileset(None)
        assert entries[0].content == TEST_CONTENT
        assert source.checksum is None

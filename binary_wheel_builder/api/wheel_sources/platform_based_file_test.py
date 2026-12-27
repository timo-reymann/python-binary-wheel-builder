import hashlib
import tempfile
from pathlib import Path

import pytest

from binary_wheel_builder.api import well_known_platforms
from binary_wheel_builder.api.wheel_sources.exceptions import (
    ChecksumMismatchException,
    SourceFileRequestFailed,
)
from binary_wheel_builder.api.wheel_sources.platform_based_file import PlatformBasedFileSource


def test_platform_based_file_invalid():
    source = PlatformBasedFileSource("package/test", {
        well_known_platforms.LINUX_GENERIC_i386: Path("linux-x86"),
    })

    with pytest.raises(SourceFileRequestFailed):
        source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)


def test_platform_based_file_valid():
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = PlatformBasedFileSource("package/test", {
            well_known_platforms.LINUX_GENERIC_i386: Path(f.name),
        })

        source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)


TEST_CONTENT = b"test"
TEST_DIGEST = hashlib.sha256(TEST_CONTENT).hexdigest()


@pytest.mark.parametrize(
    "checksum",
    [
        f"sha256:{TEST_DIGEST}",
        TEST_DIGEST,
    ],
)
def test_platform_based_file_checksum_success(checksum: str):
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = PlatformBasedFileSource("package/test", {
            well_known_platforms.LINUX_GENERIC_i386: Path(f.name),
        }, checksum=checksum)

        entries = source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
        assert entries[0].content == TEST_CONTENT


def test_platform_based_file_checksum_mismatch():
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = PlatformBasedFileSource("package/test", {
            well_known_platforms.LINUX_GENERIC_i386: Path(f.name),
        }, checksum="sha256:" + "0" * 64)

        with pytest.raises(ChecksumMismatchException):
            source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)


def test_platform_based_file_without_checksum_is_backward_compatible():
    with tempfile.NamedTemporaryFile("w") as f:
        f.write("test")
        f.flush()

        source = PlatformBasedFileSource("package/test", {
            well_known_platforms.LINUX_GENERIC_i386: Path(f.name),
        })

        entries = source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
        assert entries[0].content == TEST_CONTENT
        assert source.checksum is None

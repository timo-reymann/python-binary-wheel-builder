import hashlib
import io
from unittest import mock
from unittest.mock import MagicMock
from urllib.error import HTTPError

import pytest

from binary_wheel_builder.api import well_known_platforms
from binary_wheel_builder.api.wheel_sources.exceptions import (
    ChecksumMismatchException,
    WheelSourceException,
)
from binary_wheel_builder.api.wheel_sources.gitlab_package_registry import GitlabGenericPackageRegistrySource


@pytest.mark.parametrize(
    [
        "tag_prefix",
        "status_code",
    ], [
        ["v", 404],
        ["", 404]
    ]
)
def test_gitlab_package_registry_binary_wheel_source(tag_prefix: str, status_code: int):
    request_fail = True if status_code < 200 or status_code > 300 else False
    with mock.patch(
            "urllib.request.urlopen",
            return_value=MagicMock(return_value=None),
            side_effect=HTTPError(
                'http://example.com', status_code, 'status', {},
                None
                ) if request_fail else None
            ) as urlopen_mock:
        source = GitlabGenericPackageRegistrySource(
            {
                well_known_platforms.LINUX_GENERIC_i386: "foo-bar"
            },
            "foo-bar",
            "org/project",
            "0.0.1",
            "foo-bar"
        )

        if request_fail:
            with pytest.raises(WheelSourceException):
                source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
        else:
            source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
            urlopen_mock.read.assert_called_once()

        urlopen_mock.assert_called_once()


TEST_CONTENT = b"test"
TEST_DIGEST = hashlib.sha256(TEST_CONTENT).hexdigest()


def _mocked_urlopen(content: bytes):
    return mock.patch(
        "urllib.request.urlopen",
        return_value=io.BytesIO(content),
    )


@pytest.mark.parametrize(
    "checksum",
    [
        f"sha256:{TEST_DIGEST}",
        TEST_DIGEST,
    ],
)
def test_gitlab_package_registry_source_checksum_success(checksum: str):
    with _mocked_urlopen(TEST_CONTENT):
        source = GitlabGenericPackageRegistrySource(
            {
                well_known_platforms.LINUX_GENERIC_i386: "foo-bar"
            },
            "foo-bar",
            "org/project",
            "0.0.1",
            "foo-bar",
            checksum=checksum,
        )

        entries = source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
        assert entries[0].content == TEST_CONTENT


def test_gitlab_package_registry_source_checksum_mismatch():
    with _mocked_urlopen(TEST_CONTENT):
        source = GitlabGenericPackageRegistrySource(
            {
                well_known_platforms.LINUX_GENERIC_i386: "foo-bar"
            },
            "foo-bar",
            "org/project",
            "0.0.1",
            "foo-bar",
            checksum="sha256:" + "0" * 64,
        )

        with pytest.raises(ChecksumMismatchException):
            source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)


def test_gitlab_package_registry_source_without_checksum_is_backward_compatible():
    with _mocked_urlopen(TEST_CONTENT):
        source = GitlabGenericPackageRegistrySource(
            {
                well_known_platforms.LINUX_GENERIC_i386: "foo-bar"
            },
            "foo-bar",
            "org/project",
            "0.0.1",
            "foo-bar",
        )

        entries = source.generate_fileset(well_known_platforms.LINUX_GENERIC_i386)
        assert entries[0].content == TEST_CONTENT
        assert source.checksum is None

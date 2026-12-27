"""
Tests for the checksum verification of wheel sources
"""
import hashlib

import pytest

from binary_wheel_builder.api.wheel_sources.checksum import parse_checksum, verify_checksum
from binary_wheel_builder.api.wheel_sources.exceptions import (
    ChecksumMismatchException,
    UnsupportedChecksumAlgorithmException,
)

TEST_CONTENT = b"test"
TEST_DIGEST = hashlib.sha256(TEST_CONTENT).hexdigest()


def test_parse_checksum_with_algorithm_prefix():
    assert parse_checksum(f"sha256:{TEST_DIGEST}") == ("sha256", TEST_DIGEST)


def test_parse_checksum_bare_digest_defaults_to_sha256():
    assert parse_checksum(TEST_DIGEST) == ("sha256", TEST_DIGEST)


def test_parse_checksum_uppercase_is_normalized():
    assert parse_checksum(f"SHA256:{TEST_DIGEST.upper()}") == ("sha256", TEST_DIGEST)


def test_parse_checksum_unsupported_algorithm():
    with pytest.raises(UnsupportedChecksumAlgorithmException):
        parse_checksum(f"md5:{TEST_DIGEST}")


def test_parse_checksum_invalid_digest_characters():
    with pytest.raises(ValueError):
        parse_checksum("sha256:not-a-hex-digest")


def test_parse_checksum_invalid_digest_length():
    with pytest.raises(ValueError):
        parse_checksum("sha256:ab")


def test_verify_checksum_matching_content():
    verify_checksum(TEST_CONTENT, f"sha256:{TEST_DIGEST}")
    verify_checksum(TEST_CONTENT, TEST_DIGEST)


def test_verify_checksum_mismatch():
    with pytest.raises(ChecksumMismatchException):
        verify_checksum(TEST_CONTENT, "0" * 64)

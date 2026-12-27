"""
Optional checksum verification for content provided by wheel sources
"""
import hashlib

from binary_wheel_builder.api.wheel_sources.exceptions import (
    ChecksumMismatchException,
    UnsupportedChecksumAlgorithmException,
)

SUPPORTED_ALGORITHMS = {
    "sha256": hashlib.sha256,
}


def parse_checksum(checksum: str) -> tuple[str, str]:
    """
    Parse a "<algorithm>:<digest>" checksum string.

    A digest without an algorithm prefix is treated as sha256, e.g.
    ``9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08``.

    :param checksum: Checksum string as provided in the wheel source configuration
    :return: Tuple of the normalized algorithm name and the expected digest
    :raises UnsupportedChecksumAlgorithmException: When the algorithm is not supported
    :raises ValueError: When the digest is not a valid hex digest for the algorithm
    """
    if ":" in checksum:
        algorithm, digest = checksum.split(":", 1)
    else:
        algorithm, digest = "sha256", checksum

    algorithm = algorithm.strip().lower()
    digest = digest.strip().lower()

    if algorithm not in SUPPORTED_ALGORITHMS:
        raise UnsupportedChecksumAlgorithmException(
            f"Unsupported checksum algorithm {algorithm!r}, supported algorithms: "
            + ", ".join(sorted(SUPPORTED_ALGORITHMS.keys()))
        )

    expected_length = len(SUPPORTED_ALGORITHMS[algorithm]().hexdigest())
    try:
        int(digest, 16)
    except ValueError:
        raise ValueError(
            f"Checksum digest is not valid hexadecimal for {algorithm}: {digest!r}"
        ) from None
    if len(digest) != expected_length:
        raise ValueError(
            f"Checksum digest for {algorithm} must have {expected_length} characters, "
            f"got {len(digest)}"
        )

    return algorithm, digest


def verify_checksum(content: bytes, checksum: str) -> None:
    """
    Verify the content of a fetched binary against the expected checksum.

    :param content: Content of the fetched binary
    :param checksum: Checksum string as provided in the wheel source configuration,
                     see :func:`parse_checksum` for the accepted formats
    :raises ChecksumMismatchException: When the content does not match the expected checksum
    """
    algorithm, expected_digest = parse_checksum(checksum)
    actual_digest = SUPPORTED_ALGORITHMS[algorithm](content).hexdigest()

    if actual_digest != expected_digest:
        raise ChecksumMismatchException(
            f"Checksum mismatch: expected {algorithm} {expected_digest}, "
            f"got {algorithm} {actual_digest}"
        )

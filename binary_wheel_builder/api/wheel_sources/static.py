"""
Source for static files that can be used on all target platforms
"""
from pathlib import Path

from binary_wheel_builder.api.meta import WheelSource, WheelPlatformIdentifier, WheelFileEntry
from binary_wheel_builder.api.wheel_sources.checksum import parse_checksum, verify_checksum


class StaticLocalWheelSource(WheelSource):
    """
    Provide source from a static local executable
    """
    def __init__(self, file: Path, checksum: str | None = None):
        """
        :param file: Path to the static file used for all target platforms
        :param checksum: Optional expected checksum of the file content, e.g. ``sha256:<hex digest>``.
                         A bare hex digest is treated as sha256. When provided, the content is
                         verified when the fileset is generated and the build fails on mismatch.
        """
        self.file = file
        self.checksum = checksum

        if checksum is not None:
            parse_checksum(checksum)

    def generate_fileset(self, _: WheelPlatformIdentifier) -> list[WheelFileEntry]:
        file_content = self.file.read_bytes()

        if self.checksum is not None:
            verify_checksum(file_content, self.checksum)

        return [
            WheelFileEntry(
                path=self.file.name,
                content=file_content
            )
        ]

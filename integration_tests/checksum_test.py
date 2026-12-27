import hashlib
import os
import tempfile
import unittest
from pathlib import Path

from binary_wheel_builder import Wheel, build_wheel, well_known_platforms
from binary_wheel_builder.api.build import WheelBuildException
from binary_wheel_builder.api.wheel_sources import StaticLocalWheelSource


class ChecksumTest(unittest.TestCase):
    def _dummy_file(self) -> Path:
        script_path = os.path.abspath(__file__)
        folder_name = os.path.basename(os.path.dirname(script_path))
        return Path(f"{folder_name}/testdata/dummy")

    def _wheel(self, source) -> Wheel:
        return Wheel(
            package="dummy",
            executable="dummy",
            name="dummy",
            version="0.0.1",
            summary='Dummy is showcasing how it could look like',
            license='MIT',
            requires_python=">=3.9",
            classifier=[
                'License :: OSI Approved :: MIT License',
            ],
            project_urls={
                'Homepage': ' https://example.com',
                'Source Code': ' https://github.com/examle/example',
                'Bug Tracker': ' https://github.com/example/example/issues',
            },
            source=source,
            platforms=[
                well_known_platforms.LINUX_GENERIC_x86_64,
            ],
            add_to_path=False,
        )

    def test_checksum_mismatch_aborts_build(self):
        with self.assertRaises(WheelBuildException):
            list(build_wheel(
                self._wheel(StaticLocalWheelSource(
                    self._dummy_file(),
                    checksum="sha256:" + "0" * 64,
                )),
                Path(tempfile.mktemp())
            ))

    def test_matching_checksum_builds_wheel(self):
        dummy = self._dummy_file()
        expected = hashlib.sha256(dummy.read_bytes()).hexdigest()

        results = list(build_wheel(
            self._wheel(StaticLocalWheelSource(dummy, checksum=f"sha256:{expected}")),
            Path(tempfile.mktemp())
        ))

        self.assertEqual(1, len(results))
        self.assertTrue(Path(results[0].file_path).exists())

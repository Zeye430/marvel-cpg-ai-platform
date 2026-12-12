"""The source-data archive in the repository matches the V3 source contract file for file."""

import hashlib
import json
from pathlib import Path
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/marvel_v3_raw.zip"
CONTRACT = ROOT / "data_platform/contracts/v3/sources.json"


class RawDataArchiveTests(unittest.TestCase):
    def setUp(self):
        if not ARCHIVE.exists():
            self.skipTest("data/marvel_v3_raw.zip is not in this checkout")
        self.sources = json.loads(CONTRACT.read_text(encoding="utf-8"))["sources"]

    def test_archive_holds_exactly_the_contract_files_at_its_root(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            names = sorted(archive.namelist())
        self.assertEqual(names, sorted(source["filename"] for source in self.sources))

    def test_every_file_matches_the_contract_reference_hash(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            for source in self.sources:
                with self.subTest(file=source["filename"]):
                    digest = hashlib.sha256()
                    with archive.open(source["filename"]) as member:
                        for block in iter(lambda: member.read(1 << 20), b""):
                            digest.update(block)
                    self.assertEqual(digest.hexdigest(), source["reference_sha256"])

    def test_every_file_has_the_contract_header(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            for source in self.sources:
                with self.subTest(file=source["filename"]), archive.open(source["filename"]) as member:
                    header = member.readline().decode("utf-8-sig").strip().split(",")
                    self.assertEqual(header, [column["name"] for column in source["columns"]])


if __name__ == "__main__":
    unittest.main()

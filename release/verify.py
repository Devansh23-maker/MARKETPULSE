"""Read-only checks against the private RC and the original experiment."""
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from src import release_check
from src.profile import digest

RC = Path("artifacts/rc")
BOOK = RC / "excel/MARKETPULSE_Operations_Intelligence.xlsx"
REPORT = RC / "desktop/MARKETPULSE RC1.pbix"


def verify():
    if not __debug__:
        raise RuntimeError("Run without optimization")
    lock = json.loads(Path("artifacts/models/lock.json").read_text())
    for path, expected in lock["hashes"].items():
        assert digest(Path(path)) == expected, path
    release_check.operations()
    original = release_check.DIR
    try:
        release_check.DIR = RC / "evidence"
        assert len(release_check.desktop()) == 14
    finally:
        release_check.DIR = original

    model = "MarketPulse.SemanticModel/model.bim"
    assert digest(RC / "desktop" / model) == digest(Path("artifacts/predictive") / model)
    with zipfile.ZipFile(REPORT) as z:
        assert z.testzip() is None and z.getinfo("DataModel").file_size
        pages = [p for p in z.namelist() if p.endswith("/page.json")]
        assert len(pages) == 5
        for page in pages:
            base = page.removesuffix("page.json")
            visuals = [json.loads(z.read(p)) for p in z.namelist()
                       if p.startswith(base) and p.endswith("/visual.json")]
            assert sorted(v["position"]["tabOrder"] for v in visuals) == list(range(10))
            for v in visuals:
                assert v["visual"]["visualContainerObjects"]["general"][0]["properties"]["altText"]

    with zipfile.ZipFile(BOOK) as z:
        assert z.testzip() is None and z.getinfo("xl/model/item.data").file_size
        cells = [c for p in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", p)
                 for c in ET.fromstring(z.read(p)).findall(".//{*}c[@r='C8']")
                 if "SUMIFS(MP_queue[exposure],MP_queue[volume_rank]" in c.findtext("{*}f", "")]
        assert len(cells) == 1 and round(float(cells[0].findtext("{*}v")), 2) == 210897.96
    print("RC workbook, report, DAX, operations and frozen hashes verified")


if __name__ == "__main__":
    verify()

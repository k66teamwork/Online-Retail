"""Tải bản gốc UCI và kiểm tra SHA-256 trước khi giải nén."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import ZipFile
from hashlib import sha256

url = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
target = Path(__file__).resolve().parent / "data"
target.mkdir(exist_ok=True)
expected = (Path(__file__).with_name("sha256.txt")).read_text().split()[0]
with TemporaryDirectory(dir=target) as temp:
    archive = Path(temp) / "uci.zip"
    urlretrieve(url, archive)
    with ZipFile(archive) as bundle:
        workbook = bundle.read("online_retail_II.xlsx")
    if sha256(workbook).hexdigest() != expected:
        raise ValueError("SHA-256 khác bản dùng cho Mốc 1")
    staging = Path(temp) / "verified.xlsx"
    staging.write_bytes(workbook)
    staging.replace(target / "online_retail_II.xlsx")
print(target / "online_retail_II.xlsx")

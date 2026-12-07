"""1.28 QA: the CSV files «Trio-RMS-Export.bat» wrote from the RMS-shaped LocalDB database."""
import csv
import io
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = lambda n: list(csv.DictReader(io.StringIO((d / n).read_text(encoding="utf-8-sig"))))  # noqa: E731
it = rows("Item.csv")
sys.stdout.reconfigure(encoding="utf-8")
print(it)
assert it[0]["Description"] == "مياه 1.5 لتر" and it[0]["Price"].startswith("8.5") and it[0]["Quantity"] == "120", it[0]
assert it[1]["Description"] == 'صودا "كبيرة", باردة' and it[1]["Picture"] == "" and it[1]["Quantity"] == "-3", it[1]
cu = rows("Customer.csv")
assert cu[0]["FirstName"] == "أحمد" and cu[0]["AccountBalance"].startswith("350.5"), cu
assert rows("Alias.csv")[0]["Alias"] == "6221000000028" and rows("Category.csv")[0]["Name"] == "مياه" and rows("Supplier.csv")[0]["SupplierName"] == "شركة المياه"
print("RMS export OK")

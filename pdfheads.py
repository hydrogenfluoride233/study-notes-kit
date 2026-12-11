import sys
import pymupdf

path = sys.argv[1]
doc = pymupdf.open(path)
print(f"pages={doc.page_count}")
for i in range(doc.page_count):
    lines = [l.strip() for l in doc[i].get_text().splitlines() if l.strip()]
    head = lines[0] if lines else "(空)"
    print(f"p{i + 1}\t{head}")

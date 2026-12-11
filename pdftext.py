import sys
import pymupdf

path = sys.argv[1]
a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
b = int(sys.argv[3]) if len(sys.argv) > 3 else 5
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 800

doc = pymupdf.open(path)
print(f"pages={doc.page_count}")
for i in range(a - 1, min(b, doc.page_count)):
    text = doc[i].get_text("text").strip()
    print(f"\n=== p{i + 1} ===")
    print(text[:limit])

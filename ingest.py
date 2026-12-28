# import pymupdf

# def read_pdf(path):
#     doc = pymupdf.open(path)
#     return [{"page": i, "text": page.get_text()} for i, page in enumerate(doc, start=1)]

# for p in read_pdf("sample.pdf"):
#     print("--- Page", p["page"], "---")
#     print(p["text"][:300])

import pymupdf

def read_pdf(path):
    doc = pymupdf.open(path)
    return [{"page": i, "text": page.get_text()} for i, page in enumerate(doc, start=1)]

if __name__ == "__main__":
    for p in read_pdf("sample.pdf"):
        print("--- Page", p["page"], "---")
        print(p["text"][:300])
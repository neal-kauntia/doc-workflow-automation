import pymupdf

text = """SERVICE AGREEMENT (fictional)
This agreement is between Acme Pvt Ltd (Client) and Bolt Services (Vendor).
1. The Vendor shall deliver the design report by 15 February 2027.
2. The Client shall pay each invoice within 30 days of receiving it.
3. The Vendor shall fix reported defects promptly.
4. Either party may end this agreement by giving 60 days written notice."""

doc = pymupdf.open()
page = doc.new_page()
page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), text, fontsize=11)
doc.save("contract.pdf")
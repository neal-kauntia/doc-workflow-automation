import pymupdf

pages = [
"""SERVICE AGREEMENT (fictional)
Effective date: 1 January 2027
Between Nova Retail Ltd (Client) and Pixel Labs (Vendor).
The Client's head office is in Pune.
1. The Vendor shall submit the project plan by 10 January 2027.
2. The Vendor shall send a status report by the 5th of every month.
3. Both parties must keep shared information confidential.
4. The Vendor may use subcontractors.""",
"""5. The Client shall pay each invoice within 45 days of its date.
6. The final system is to be delivered no later than 30 June 2027.
7. This agreement renews on 31 December 2027 unless either party
gives notice at least 60 days before that date.""",
]

doc = pymupdf.open()
for text in pages:
    page = doc.new_page()
    page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), text, fontsize=11)
doc.save("contract2.pdf")
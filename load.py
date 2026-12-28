from extract import extract
from db import save, list_obligations

print(save("contract.pdf", extract("contract.pdf")), "saved")
for row in list_obligations("pending"):
    print(row, "\n")
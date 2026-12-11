"""Bill (receipt) text, UPI payment link, QR code and printing."""
import os
import textwrap
import subprocess
import sys

import storage

# ------------- EDIT THESE FOR YOUR PROJECT -------------
UPI_ID = "yourname@upi"                # <-- put your own UPI ID here (PhonePe / GPay / any UPI app)
SHOP = "F O O D I E"
TAGLINE = "Online Food Ordering System"
ADDRESS = "12, Main Road, Your City - 600 001"
PHONE = "PH: 98765 43210"
GSTIN = "GSTIN: 33ABCDE1234F1Z5"
# --------------------------------------------------------
W = 44
BILL_DIR = os.path.join(storage.DIR, "bills")


def upi_link(amount, ref):
    return f"upi://pay?pa={UPI_ID}&pn=FOODIE&am={amount:.2f}&cu=INR&tn={ref}"


def qr_image(data, size=260):
    """Return a PIL image of the QR code (needs:  pip install qrcode)."""
    import qrcode
    from PIL import Image, ImageDraw
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    box = max(1, size // n)
    im = Image.new("RGB", (n * box, n * box), "white")
    d = ImageDraw.Draw(im)
    for y, row in enumerate(m):
        for x, on in enumerate(row):
            if on:
                d.rectangle([x * box, y * box, (x + 1) * box - 1, (y + 1) * box - 1], fill="black")
    return im


def _line(a, b):
    return a + str(b).rjust(W - len(a))


def make_bill(o):
    p = o.get("payment") or {}
    paid = p.get("status") == "Paid"
    c = lambda s: s.center(W)
    gross = sum(i["price"] * i["qty"] for i in o["items"])
    qty = sum(i["qty"] for i in o["items"])
    L = [c(SHOP), c(TAGLINE), c(ADDRESS), c(PHONE), c(GSTIN), c("TAX INVOICE / CASH BILL"), "-" * W,
         _line("Bill No : " + o["id"], o.get("placed", "")), "Customer: " + o["user"], "-" * W,
         f"{'Item':<18}{'Price':>8}{'Qty':>5}{'Total':>11}", "-" * W]
    for i in o["items"]:
        L.append(f"{i['name'][:18]:<18}{i['price']:>8.2f}{i['qty']:>5}{i['price'] * i['qty']:>11.2f}")
        L.append("   (" + i["rest"][:36] + ")")
    d = o.get("delivery")
    if d:
        L += ["-" * W, "Deliver to : " + d["area"]]
        for k, part in enumerate(textwrap.wrap(" > ".join(d["route"]), W - 13)):
            L.append(("Route      : " if k == 0 else " " * 13) + part)
        L.append(f"Est. time  : ~{d['eta']} min ({d['hops']} road hops)")
    L += ["-" * W, _line("Total Quantity", qty), _line("Gross Total", f"{gross:.2f}"),
          _line("Delivery Charges (FREE)", "0.00"), _line("Discount", "0.00"),
          "=" * W, _line("NET AMOUNT (Rs)", f"{o['total']:.2f}"), "=" * W,
          "Payment Mode : " + p.get("method", "-"),
          "Status       : " + ("PAID" if paid else "TO BE PAID ON DELIVERY")]
    if p.get("txn"):
        L.append("Txn ID       : " + p["txn"])
    if p.get("time"):
        L.append("Paid on      : " + p["time"])
    L += ["-" * W, c("Thank you! Get back soon :)"), c("Delivery was FREE for you")]
    return "\n".join(L)


def save_bill(o):
    os.makedirs(BILL_DIR, exist_ok=True)
    path = os.path.join(BILL_DIR, o["id"] + ".txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(make_bill(o))
    return path


def print_file(path):
    """Send the bill to the default printer. Falls back to opening the file (then press Ctrl+P)."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(path, "print")
        else:
            subprocess.run(["lp", path], check=True)
        return True
    except Exception:
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.run(["open", path])
            else:
                subprocess.run(["xdg-open", path])
        except Exception:
            pass
        return False

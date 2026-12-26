"""Make the QR codes for Soline's street sign, open-house door and listing pages, in swfl/assets/qr/.

    pip install segno
    python3 swfl/qr_codes.py                       # every code
    python3 swfl/qr_codes.py qr-464-willet-ave     # only the codes named

Each code is written as SVG and PDF (vector, for sign printers) and PNG (48 px per module, 600 dpi), black on
white with the standard 4-module white border. Error correction Q: a quarter of the code can be dirty or covered
and it still scans. The street sign opens /sign (the links page under its own address, so the website's Stats
count sign scans apart from /links); short addresses make small codes with big squares, which scan from farther.
Each listing in listings/listings.py gets qr-<slug>, opening its page (on this site, or on southcapeflorida.com for a
Cape Coral listing, "home": "cape"), for flyers, signs and the open-house table.

The door page, assets/qr/open-house-sign-in-letter.pdf, is open-house-sign-in-letter.html printed from Chrome
(Letter, margins None, background graphics on). After changing the door code, paste the new SVG into the HTML's
<div class="qr"> and print it again.
"""
import os
import re
import sys

import segno

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "qr")
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "listings"))
from listings import LISTINGS  # noqa: E402

CODES = {
    "qr-street-sign": "https://solinesellsswfl.com/sign",
    "qr-open-house-door": "https://solinesellsswfl.com/open-house",
}
SITES = {"swfl": "https://solinesellsswfl.com", "cape": "https://southcapeflorida.com"}
CODES.update({f"qr-{lst['slug']}": f"{SITES[lst['home']]}/{lst['slug']}" for lst in LISTINGS})

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    unknown = [n for n in only if n not in CODES]
    if unknown:
        sys.exit(f"No such code: {', '.join(unknown)}. Codes: {', '.join(CODES)}")
    for name, url in CODES.items():
        if only and name not in only:
            continue
        q = segno.make_qr(url, error="q", boost_error=False)
        base = os.path.join(OUT, name)
        q.save(base + ".svg", scale=10, border=4, dark="#000000", light="#ffffff", xmldecl=False,
               title="QR code: " + url, desc=url)
        svg = open(base + ".svg", encoding="utf-8").read()   # segno writes no viewBox; add one so the SVG scales
        m = re.match(r'<svg xmlns="http://www.w3.org/2000/svg" width="(\d+)" height="(\d+)"', svg)
        if m and "viewBox" not in svg[:300]:
            svg = svg.replace(m.group(0), m.group(0) + f' viewBox="0 0 {m.group(1)} {m.group(2)}"', 1)
            open(base + ".svg", "w", encoding="utf-8").write(svg)
        q.save(base + ".png", scale=48, border=4, dark="#000000", light="#ffffff", dpi=600)
        q.save(base + ".pdf", scale=10, border=4, dark="#000000")
        print(f"{name}: {url} (version {q.version}, error {q.error}, {q.symbol_size(scale=1, border=0)[0]} modules)")

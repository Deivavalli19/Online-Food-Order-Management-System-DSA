"""Food photos for the Tkinter app (needs Pillow:  pip install pillow)."""
import os
import re
import zlib

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageTk

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "images")
_cache = {}

# keyword in item name -> photo file in  images/
KEYWORDS = [("pizza", "pizza"), ("burger", "burger"), ("sandwich", "burger"), ("wrap", "burgerfries"),
            ("nuggets", "fries"), ("fries", "fries"), ("biryani", "biryani"), ("pulao", "biryani"),
            ("noodle", "noodles"), ("dosa", "dosa"), ("brownie", "cake"), ("cake", "cake"), ("juice", "juice")]
# default photos per category (one is picked by the item name so cards are not all identical)
BY_CAT = {"Veg": ["dosa", "noodles"], "Non-Veg": ["biryani", "noodles"], "Dessert": ["cake"],
          "Fresh Juice": ["juice"], "Fast Food": ["burgerfries", "pizza", "fries"]}


def photo_path(item):
    """1) images/items/<item-name>.jpg   2) keyword photo   3) category photo"""
    slug = re.sub(r"[^a-z0-9]+", "-", item["name"].lower()).strip("-")
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        p = os.path.join(IMG, "items", slug + ext)
        if os.path.exists(p):
            return p
    n = item["name"].lower()
    for k, v in KEYWORDS:
        if k in n:
            return named(v)
    choices = BY_CAT.get(item.get("cat"), ["dosa"])
    return named(choices[zlib.crc32(n.encode()) % len(choices)])


EXTS = (".jpg", ".jpeg", ".png", ".webp")
# if a photo is missing, try these instead (so a tile is never an empty beige circle)
ALIASES = {"dosa": ["palak-paneer", "paneer-butter-masala"], "biryani": ["chicken-biryani", "veg-biryani"],
           "noodles": ["chicken-65", "veg-pulao"], "cake": ["gulab-jamun", "chocolate-brownie"],
           "coke": ["orange-juice", "mango-juice"],
           "juice": ["orange-juice", "mango-juice", "watermelon-juice", "pineapple-juice", "sweet-lime-juice", "pomegranate-juice", "coke"], "burger": ["veg-burger"], "burgerfries": ["veg-burger", "french-fries"],
           "pizza": ["cheese-pizza"], "fries": ["french-fries"], "hero": ["butter-chicken", "chicken-biryani"],
           "paneer-butter-masala": ["dosa"], "palak-paneer": ["dosa"], "chicken-biryani": ["biryani"],
           "butter-chicken": ["biryani"], "gulab-jamun": ["cake"], "orange-juice": ["coke"], "cheese-pizza": ["pizza"],
           "veg-burger": ["burger"], "french-fries": ["fries"], "chicken-65": ["noodles"]}


def find(name):
    """Look for images/<name>.jpg and images/items/<name>.jpg (also png / jpeg / webp)."""
    for folder in (IMG, os.path.join(IMG, "items")):
        for ext in EXTS:
            p = os.path.join(folder, name + ext)
            if os.path.exists(p):
                return p
    return None


def any_photo(seed=""):
    files = []
    for folder in (os.path.join(IMG, "items"), IMG):
        if os.path.isdir(folder):
            files += [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(EXTS)]
    return files[zlib.crc32(seed.encode()) % len(files)] if files else None


def named(name):
    for n in [name] + ALIASES.get(name, []):
        p = find(n)
        if p:
            return p
    return any_photo(name) or os.path.join(IMG, name + ".jpg")


def pil(path, w, h, radius=0, circle=False, ring=0, contain=False):
    """Return an RGBA PIL image: cropped to fill w x h, optional rounded top corners / circle / white ring."""
    try:
        im = Image.open(path).convert("RGB")
    except Exception:
        im = Image.new("RGB", (w, h), "#F3D9C7")
    if contain:                                 # show the WHOLE photo, soft blurred background fills the sides
        bg = ImageOps.fit(im, (w, h), method=Image.LANCZOS).filter(ImageFilter.GaussianBlur(16))
        bg = Image.blend(bg, Image.new("RGB", (w, h), "white"), 0.25)
        fg = ImageOps.contain(im, (w, h), method=Image.LANCZOS)
        bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
        im = bg.convert("RGBA")
    else:                                       # fill the box (edges are cropped)
        im = ImageOps.fit(im, (w, h), method=Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (w, h), 255)
    if circle:
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, w - 1, h - 1), fill=255)
    elif radius:
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1 + radius), radius=radius, fill=255)
    im.putalpha(mask)
    if circle and ring:
        base = Image.new("RGBA", (w + 2 * ring, h + 2 * ring), (0, 0, 0, 0))
        ImageDraw.Draw(base).ellipse((0, 0, w + 2 * ring - 1, h + 2 * ring - 1), fill=(255, 255, 255, 255))
        base.paste(im, (ring, ring), im)
        return base
    return im


def photo(path, w, h, radius=0, circle=False, ring=0, contain=False):
    key = (path, w, h, radius, circle, ring, contain)
    if key not in _cache:                       # cache also keeps a reference so Tk does not delete it
        _cache[key] = ImageTk.PhotoImage(pil(path, w, h, radius, circle, ring, contain))
    return _cache[key]


def from_pil(img):
    return ImageTk.PhotoImage(img)
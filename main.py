"""FOODIE - Online Food Order Management System (v3: + animated DSA Lab for all 4 phases)
Setup :  pip install pillow qrcode
Run   :  python main.py
Logins:  admin@foodie.com / admin123   |   user@foodie.com / user123   (or Sign Up)"""
import time
import tkinter as tk
from datetime import datetime, timedelta
from math import sin
from tkinter import messagebox, ttk

try:
    import media
except ImportError:
    raise SystemExit("Pillow is missing.  Run:  pip install pillow qrcode")
import billing
import storage
from algos import (COMPLEXITY, backtrack_exact, binary_search, greedy_value, insertion_sort,
                   knapsack, linear_search, merge_sort)
from data import AREA_EDGES, CATEGORIES, RESTAURANTS, build_menu
from ds import BST, BinaryTree, Graph, LinkedList, Queue, Stack, check_brackets, eval_postfix
from lab import DSALab                      # animated DSA Lab (all 4 phases) for customer + admin

ORANGE, DARK, BG, WHITE = "#F4511E", "#1B2432", "#F5F5F7", "#FFFFFF"
GREEN, GREY, PEACH, RED, GOLD = "#2E9E5B", "#8A8F98", "#FDE3D3", "#E53935", "#F5A623"
F = "Segoe UI"
STAGES = ["Order Placed", "Confirmed", "Preparing", "Out for Delivery", "Delivered"]
STAGE_ICONS = ["📝", "✔", "🍳", "🛵", "🏠"]
STAGE_SECS = 8
# ---- MENU PHOTO SIZE: change these numbers ----
CARD_WIDTH = 280      # MENU PAGE SIZE: smaller number = smaller cards and photos (more cards in a row), e.g. 220 / 250 / 300
PHOTO_RATIO = 0.6     # photo height = card width x this number  (0.6 = normal, 0.5 = flatter, 0.8 = taller)
PHOTO_MIN_H = 130    # smallest photo height in pixels
PHOTO_MAX_H = 170    # biggest photo height in pixels
PHOTO_FULL = True    # True = show the WHOLE picture, nothing cut off  |  False = fill the box and crop the edges
CAT_PHOTO = {"Veg": "paneer-butter-masala", "Non-Veg": "chicken-biryani", "Dessert": "gulab-jamun",
             "Fresh Juice": "orange-juice", "Fast Food": "cheese-pizza"}
METHODS = {"PhonePe": ("💜  PhonePe", "PhonePe (UPI)", "#5F259F"),
           "GPay": ("🔵  Google Pay", "Google Pay (UPI)", "#1A73E8"),
           "COD": ("💵  Cash on Delivery", "Cash on Delivery", GREEN)}


def btn(parent, text, cmd, bg=ORANGE, fg=WHITE, size=10, padx=14, pady=6):
    return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                     relief="flat", bd=0, cursor="hand2", font=(F, size, "bold"), padx=padx, pady=pady)


def grouped(items):
    d = {}
    for i in items:
        k = (i["rest"], i["name"])
        if k in d:
            d[k][1] += 1
        else:
            d[k] = [i, 1]
    return [tuple(v) for v in d.values()]


def make_tree(parent, cols, widths, height=12):
    t = ttk.Treeview(parent, columns=cols, show="headings", height=height)
    for c, w in zip(cols, widths):
        t.heading(c, text=c)
        t.column(c, width=w)
    return t


def stars(n):
    return "★" * n + "☆" * (5 - n)


def pay_text(o):
    p = o.get("payment")
    return f"{p['method']} · {p['status']}" if p else "—"


def center(win, w, h):
    r = win.master.winfo_toplevel()
    x, y = r.winfo_x() + max(0, (r.winfo_width() - w) // 2), r.winfo_y() + max(0, (r.winfo_height() - h) // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")


_SCROLLERS, _wheel_bound = [], []


def _on_wheel(e):                              # one global handler: scrolls the area under the mouse pointer
    for s in list(_SCROLLERS):
        try:
            a = s.area
            if (a.winfo_rootx() <= e.x_root < a.winfo_rootx() + a.winfo_width()
                    and a.winfo_rooty() <= e.y_root < a.winfo_rooty() + a.winfo_height()):
                n = int(-e.delta / 40) or (-1 if e.delta > 0 else 1)
                s.c.yview_scroll(n, "units")
                return
        except tk.TclError:
            _SCROLLERS.remove(s)


class ScrollFrame(tk.Frame):
    def __init__(self, parent, bg, area=None):
        super().__init__(parent, bg=bg)
        self.area = area or self                # region where the mouse wheel scrolls this frame
        self.c = tk.Canvas(self, bg=bg, highlightthickness=0, yscrollincrement=30)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.c.yview)
        self.inner = tk.Frame(self.c, bg=bg)
        win = self.c.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.c.configure(scrollregion=self.c.bbox("all")))
        self.c.bind("<Configure>", lambda e: self.c.itemconfig(win, width=e.width))
        self.c.configure(yscrollcommand=sb.set)
        self.c.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        _SCROLLERS.append(self)
        if not _wheel_bound:
            self.bind_all("<MouseWheel>", _on_wheel)
            _wheel_bound.append(True)

    def destroy(self):
        if self in _SCROLLERS:
            _SCROLLERS.remove(self)
        super().destroy()


class Animated(tk.Frame):
    """Frame that can run a safe repeating animation (stops automatically when destroyed)."""
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self._alive = True

    def destroy(self):
        self._alive = False
        super().destroy()

    def run(self, fn, ms):
        root = self.winfo_toplevel()

        def step():
            if self._alive:
                fn()
                root.after(ms, step)
        root.after(ms, step)


# ============================================================ DATA STORE (+ JSON)
class Store:
    def __init__(self):
        self.menu, self.orders, self.pending = LinkedList(), LinkedList(), Queue()
        for item in storage.load("menu", None) or build_menu():
            self.menu.insert(item)
        self.users = storage.load("users", None) or [
            {"name": "Admin", "email": "admin@foodie.com", "pw": storage.hash_pw("admin123"), "role": "admin"},
            {"name": "Demo User", "email": "user@foodie.com", "pw": storage.hash_pw("user123"), "role": "customer"}]
        for o in storage.load("orders", []):
            self.orders.insert(o)
            if o["stage"] == 0:
                self.pending.enqueue(o)
        self.auto = False
        self.save_menu(); self.save_orders(); storage.save("users", self.users)

    def save_menu(self):
        storage.save("menu", self.menu.to_list())

    def save_orders(self):
        storage.save("orders", self.orders.to_list())

    def login(self, email, pw):
        return next((u for u in self.users if u["email"] == email.lower() and u["pw"] == storage.hash_pw(pw)), None)

    def signup(self, name, email, pw):
        if any(u["email"] == email.lower() for u in self.users):
            return None
        u = {"name": name, "email": email.lower(), "pw": storage.hash_pw(pw), "role": "customer"}
        self.users.append(u)
        storage.save("users", self.users)
        return u

    def used_txns(self):
        return {(o.get("payment") or {}).get("txn") for o in self.orders.to_list()}

    def place(self, user, groups, total, payment, delivery=None):
        n = max([int(o["id"][3:]) for o in self.orders.to_list()] or [1000]) + 1
        o = {"id": f"ORD{n}", "user": user["name"], "email": user["email"], "total": total, "stage": 0,
             "t": time.time(), "placed": datetime.now().strftime("%d %b %Y, %I:%M %p"),
             "payment": payment, "review": None, "delivery": delivery,
             "items": [{"name": i["name"], "rest": i["rest"], "price": i["price"], "qty": q} for i, q in groups]}
        self.orders.insert(o)
        self.pending.enqueue(o)          # queue: first come, first served
        self.save_orders()
        billing.save_bill(o)             # bill goes to data/bills/ORDxxxx.txt  (admin can view / print it)
        return o

    def set_review(self, o, n, comment):
        o["review"] = {"stars": n, "comment": comment, "at": datetime.now().strftime("%d %b %Y, %I:%M %p")}
        self.save_orders()

    def cash_collected(self, o):
        if o.get("payment") and o["payment"]["status"] != "Paid":
            o["payment"].update(status="Paid", time=datetime.now().strftime("%d %b %Y, %I:%M %p"))
            self.save_orders()
            billing.save_bill(o)

    def accept_next(self):
        o = self.pending.dequeue()
        if o:
            o["stage"], o["t"] = 1, time.time()
            self.save_orders()
        return o

    def tick(self):
        changed = False
        while self.auto and self.pending.size:
            self.accept_next(); changed = True
        now = time.time()
        for o in self.orders.to_list():
            if 1 <= o["stage"] < 4 and now - o["t"] >= STAGE_SECS:
                o["stage"] += 1; o["t"] = now; changed = True
        if changed:
            self.save_orders()


# ============================================================ LOGIN PAGE (animated)
class LoginPage(Animated):
    S, PITCH = 170, 196

    def __init__(self, app):
        super().__init__(app.root, bg=PEACH)
        self.app, self.signup = app, False
        self.cv = tk.Canvas(self, width=640, bg="#FFD8C2", highlightthickness=0)
        self.cv.pack(side="left", fill="y")
        names = [["cheese-pizza", "chicken-65", "gulab-jamun", "veg-burger", "palak-paneer", "french-fries"],
                 ["chicken-biryani", "paneer-butter-masala", "chocolate-brownie", "orange-juice", "butter-chicken", "veg-sandwich"],
                 ["rasmalai", "mutton-curry", "veg-biryani", "cheesecake", "fish-fry", "mango-juice"]]
        self.cols = []
        for c, col in enumerate(names):
            x, items = 40 + c * self.PITCH, []
            for i, n in enumerate(col):
                y = -self.S + i * self.PITCH + c * 70
                img = media.photo(media.named(n), self.S, self.S, circle=True, ring=5)
                items.append([self.cv.create_image(x, y, anchor="nw", image=img), y])
            self.cols.append({"x": x, "dy": (-1.6, 1.3, -1.1)[c], "items": items})
        ov = tk.Frame(self.cv, bg=WHITE, padx=24, pady=10)
        ov.place(relx=0.5, rely=0.95, anchor="s")
        tk.Label(ov, text="🍴 FOODIE", fg=ORANGE, bg=WHITE, font=(F, 20, "bold")).pack()
        tk.Label(ov, text="Hot & fresh food · FREE delivery", fg=GREY, bg=WHITE, font=(F, 10)).pack()
        self.right = tk.Frame(self, bg=PEACH)
        self.right.pack(side="left", fill="both", expand=True)
        self.card = tk.Frame(self.right, bg=WHITE, padx=40, pady=30)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        self.build()
        self.run(self.animate, 33)

    def animate(self):
        H, L = max(self.cv.winfo_height(), 700), self.PITCH * 6
        for col in self.cols:
            for it in col["items"]:
                it[1] += col["dy"]
                if col["dy"] < 0 and it[1] < -self.S - 12:
                    it[1] += L
                elif col["dy"] > 0 and it[1] > H + 12:
                    it[1] -= L
                self.cv.coords(it[0], col["x"], it[1])

    def build(self):
        for w in self.card.winfo_children():
            w.destroy()
        c, su = self.card, self.signup
        tk.Label(c, text="Create Account" if su else "Welcome Back!", font=(F, 22, "bold"), bg=WHITE).pack()
        tk.Label(c, text="Sign up to order food" if su else "Login to your account", fg=GREY, bg=WHITE).pack(pady=(0, 12))
        self.name = self.field("Full name") if su else None
        self.email = self.field("Email")
        self.pw = self.field("Password", show="•")
        btn(c, "Sign Up" if su else "Login", self.submit, size=12, pady=10).pack(fill="x", pady=(14, 6))
        self.msg = tk.Label(c, text="", fg=RED, bg=WHITE)
        self.msg.pack()
        sw = tk.Label(c, text="Already have an account? Login" if su else "Don't have an account? Sign Up",
                      fg="#1565C0", bg=WHITE, cursor="hand2")
        sw.pack(pady=6)
        sw.bind("<Button-1>", lambda e: self.toggle())
        if not su:
            tk.Label(c, text="Admin: admin@foodie.com / admin123\nUser: user@foodie.com / user123",
                     fg=GREY, bg=WHITE, font=(F, 8)).pack(pady=6)

    def field(self, label, show=""):
        tk.Label(self.card, text=label, bg=WHITE, anchor="w", font=(F, 9, "bold")).pack(fill="x")
        e = tk.Entry(self.card, font=(F, 12), width=32, show=show, relief="solid", bd=1)
        e.pack(pady=(2, 8), ipady=6)
        e.bind("<Return>", lambda ev: self.submit())
        return e

    def toggle(self):
        self.signup = not self.signup
        self.build()

    def submit(self):
        email, pw = self.email.get().strip(), self.pw.get()
        if self.signup:
            name = self.name.get().strip()
            if not name or "@" not in email or len(pw) < 4:
                return self.msg.config(text="Enter name, valid email, password (4+ chars)")
            u = self.app.store.signup(name, email, pw)
            if not u:
                return self.msg.config(text="Email already registered")
        else:
            u = self.app.store.login(email, pw)
            if not u:
                return self.msg.config(text="Invalid email or password")
        self.app.enter(u)


# ============================================================ CUSTOMER SHELL + PAGES
class Shell(tk.Frame):
    def __init__(self, app):
        super().__init__(app.root, bg=BG)
        self.app, self.store, self.user = app, app.store, app.user
        self.cart, self.f, self.page, self.holder = Stack(), {"cat": "All", "rest": "All Restaurants", "q": ""}, None, None
        nav = tk.Frame(self, bg=WHITE, height=66)
        nav.pack(fill="x")
        nav.pack_propagate(False)
        logo = tk.Frame(nav, bg=WHITE)
        logo.pack(side="left", padx=22)
        tk.Label(logo, text="🍴 FOODIE", font=(F, 19, "bold"), fg=ORANGE, bg=WHITE).pack(anchor="w")
        tk.Label(logo, text="Online Food Ordering", font=(F, 7), fg=GREY, bg=WHITE).pack(anchor="w")
        mid = tk.Frame(nav, bg=WHITE)
        mid.pack(side="left", padx=40)
        self.links = {}
        for key, label in (("home", "Home"), ("menu", "Menu"), ("cart", "Cart"), ("track", "Track Order"), ("lab", "🧠 DSA Lab")):
            l = tk.Label(mid, text=label, bg=WHITE, font=(F, 11), cursor="hand2", padx=14)
            l.pack(side="left")
            l.bind("<Button-1>", lambda e, k=key: self.go(k))
            self.links[key] = l
        btn(nav, "Logout", app.logout, bg=DARK, size=9).pack(side="right", padx=16)
        self.badge = tk.Label(nav, font=(F, 8, "bold"), fg=WHITE, bg=WHITE)
        self.badge.pack(side="right")
        cb = tk.Label(nav, text="🛒", font=("Segoe UI Emoji", 17), bg=WHITE, cursor="hand2")
        cb.pack(side="right")
        cb.bind("<Button-1>", lambda e: self.go("cart"))
        tk.Label(nav, text=f"Hello, {self.user['name']} 👤", bg=WHITE, font=(F, 10)).pack(side="right", padx=16)
        tk.Label(nav, text="🚚 FREE DELIVERY", bg=GREEN, fg=WHITE, font=(F, 9, "bold"), padx=8, pady=3).pack(side="right")
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)
        self.go("home")

    def go(self, key):
        if self.holder:
            self.holder.destroy()
        for k, l in self.links.items():
            l.config(fg=ORANGE if k == key else DARK, font=(F, 11, "bold" if k == key else "normal"))
        cls = {"home": HomePage, "menu": MenuPage, "cart": CartPage, "track": TrackPage, "lab": DSALab}[key]
        if key in ("menu", "lab"):
            self.holder = self.page = cls(self.body, self)
        else:                                   # Home / Cart / Track scroll normally with the mouse wheel
            self.holder = ScrollFrame(self.body, BG)
            self.page = cls(self.holder.inner, self)
            self.page.pack(fill="x", anchor="n")
        self.holder.pack(fill="both", expand=True)
        self.update_badge()

    def open_lab(self, phase, key, param=None):          # 'Watch how it works' buttons jump straight to an animation
        self.go("lab")
        self.page.jump(phase, key, param)

    def items(self):
        return self.cart.to_list()

    def add(self, item):
        self.cart.push(item)
        self.update_badge()

    def set_items(self, lst):
        self.cart = Stack()
        for i in lst:
            self.cart.push(i)
        self.update_badge()

    def update_badge(self):
        n = len(self.items())
        self.badge.config(text=f" {n} " if n else "", bg=RED if n else WHITE)

    def live(self):
        if hasattr(self.page, "live"):
            self.page.live()


class HomePage(Animated):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.t = sh, 0.0
        HB = "#F1EEEA"
        hero = tk.Frame(self, bg=HB)
        hero.pack(fill="x")
        left = tk.Frame(hero, bg=HB)
        left.pack(side="left", padx=60, pady=26)
        tk.Label(left, text="Delicious Food", font=(F, 38, "bold"), bg=HB).pack(anchor="w")
        tk.Label(left, text="Delivered Fast", font=(F, 38, "bold"), fg=ORANGE, bg=HB).pack(anchor="w")
        tk.Label(left, text="Order your favorite food from the best\nrestaurants near you. Delivery is FREE!",
                 font=(F, 12), justify="left", bg=HB).pack(anchor="w", pady=10)
        row = tk.Frame(left, bg=HB)
        row.pack(anchor="w", pady=6)
        self.q = tk.Entry(row, font=(F, 12), width=30, relief="solid", bd=1)
        self.q.pack(side="left", ipady=7)
        btn(row, "Search", self.search, size=11, pady=7).pack(side="left")
        feats = tk.Frame(left, bg=HB)
        feats.pack(anchor="w", pady=14)
        for ic, t, s in (("🚚", "Fast Delivery", "On time, every time"), ("🏅", "Best Quality", "Fresh & delicious"),
                         ("💳", "Easy Payment", "PhonePe · GPay · COD")):
            f = tk.Frame(feats, bg=HB)
            f.pack(side="left", padx=(0, 24))
            tk.Label(f, text=ic, font=("Segoe UI Emoji", 20), bg=HB).pack(side="left")
            tk.Label(f, text=f"{t}\n{s}", font=(F, 9), justify="left", bg=HB).pack(side="left", padx=6)
        c = tk.Canvas(hero, width=470, height=380, bg=HB, highlightthickness=0)
        c.pack(side="right", padx=40)
        self.c, self.floaters = c, []
        for name, size, x, y, amp, ph in (("hero", 300, 235, 190, 7, 0.0), ("cheese-pizza", 104, 60, 80, 10, 1.5),
                                          ("veg-burger", 100, 410, 80, 9, 3.0), ("french-fries", 92, 415, 310, 11, 4.2),
                                          ("palak-paneer", 96, 62, 305, 8, 5.4)):
            img = media.photo(media.named(name), size, size, circle=True, ring=5)
            self.floaters.append((c.create_image(x, y, image=img), x, y, amp, ph))
        self.run(self.animate, 40)
        tk.Label(self, text="Popular Categories", font=(F, 16, "bold"), bg=BG).pack(anchor="w", padx=60, pady=(16, 6))
        row = tk.Frame(self, bg=BG)
        row.pack(anchor="w", padx=54)
        for cat in CATEGORIES:
            t = tk.Frame(row, bg=WHITE, highlightbackground="#E6E6E6", highlightthickness=1, cursor="hand2")
            t.pack(side="left", padx=7)
            img = media.photo(media.named(CAT_PHOTO[cat]), 92, 92, circle=True)
            ws = (t, tk.Label(t, image=img, bg=WHITE, padx=14, pady=10), tk.Label(t, text=cat, font=(F, 10, "bold"), bg=WHITE, pady=6, width=13))
            for w in ws[1:]:
                w.pack(padx=12)
            for w in ws:
                w.bind("<Button-1>", lambda e, c=cat: self.pick(c))
        tk.Label(self, text="Top Restaurants", font=(F, 14, "bold"), bg=BG).pack(anchor="w", padx=60, pady=(14, 4))
        chips = tk.Frame(self, bg=BG)
        chips.pack(anchor="w", padx=56)
        for n, (r, area, _) in enumerate(RESTAURANTS):
            btn(chips, r, lambda r=r: self.pick(None, r), bg=WHITE, fg=DARK, size=9, pady=3).grid(row=n // 6, column=n % 6, padx=4, pady=3, sticky="ew")

    def animate(self):                       # floating (bobbing) food photos
        self.t += 0.07
        for item, x, y, amp, ph in self.floaters:
            self.c.coords(item, x, y + amp * sin(self.t + ph))

    def search(self):
        self.sh.f.update(q=self.q.get().strip(), cat="All", rest="All Restaurants")
        self.sh.go("menu")

    def pick(self, cat=None, rest=None):
        self.sh.f.update(q="", cat=cat or "All", rest=rest or "All Restaurants")
        self.sh.go("menu")


class MenuPage(tk.Frame):
    SORTS = ["Popularity", "Price: Low → High", "Price: High → Low", "Rating: High → Low", "Name: A → Z"]

    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh = sh
        side = tk.Frame(self, bg=WHITE, width=210)
        side.pack(side="left", fill="y", padx=(12, 0), pady=12)
        side.pack_propagate(False)
        tk.Label(side, text="Categories", font=(F, 12, "bold"), bg=WHITE).pack(anchor="w", padx=14, pady=10)
        self.cl = {}
        for c in ["All"] + CATEGORIES:
            l = tk.Label(side, text=c, anchor="w", padx=14, pady=6, bg=WHITE, cursor="hand2", font=(F, 11))
            l.pack(fill="x")
            l.bind("<Button-1>", lambda e, c=c: self.set_cat(c))
            self.cl[c] = l
        tk.Label(side, text="Restaurant", font=(F, 12, "bold"), bg=WHITE).pack(anchor="w", padx=14, pady=(18, 4))
        self.rest = ttk.Combobox(side, values=["All Restaurants"] + [r[0] for r in RESTAURANTS], state="readonly", width=22)
        self.rest.set(sh.f["rest"])
        self.rest.pack(padx=14)
        self.rest.bind("<<ComboboxSelected>>", lambda e: self.render())
        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=12, pady=12)
        top = tk.Frame(main, bg=BG)
        top.pack(fill="x")
        self.q = tk.StringVar(value=sh.f["q"])
        tk.Label(top, text="🔍", bg=BG, font=("Segoe UI Emoji", 12)).pack(side="left")
        tk.Entry(top, textvariable=self.q, font=(F, 12), width=34, relief="solid", bd=1).pack(side="left", ipady=6, padx=4)
        tk.Label(top, text="(name, or exact price)", fg=GREY, bg=BG, font=(F, 8)).pack(side="left")
        self.sort = ttk.Combobox(top, values=self.SORTS, state="readonly", width=20)
        self.sort.current(0)
        self.sort.pack(side="right")
        tk.Label(top, text="Sort By:", bg=BG).pack(side="right", padx=6)
        self.sort.bind("<<ComboboxSelected>>", lambda e: self.render())
        btn(top, "🎬 See algorithm", self.watch, bg=DARK, size=8, pady=3).pack(side="right", padx=10)
        self.info = tk.Label(main, bg=BG, fg=GREY, anchor="w")
        self.info.pack(fill="x", pady=4)
        self.grid_area = ScrollFrame(main, BG, area=self)
        self.grid_area.pack(fill="both", expand=True)
        self.q.trace_add("write", lambda *a: self.render())
        self.cw_last, self.job = 0, None
        self.grid_area.c.bind("<Configure>", self.resized, add="+")
        self.render()

    def resized(self, e):                       # window resized / maximised -> redraw so photos fit the cards
        if abs(e.width - self.cw_last) > 40:
            root = self.winfo_toplevel()
            if self.job:
                root.after_cancel(self.job)
            self.job = root.after(200, lambda: self.winfo_exists() and self.render())

    def set_cat(self, c):
        self.sh.f["cat"] = c
        self.render()

    def watch(self):                              # Phase 3 animation using what the customer typed
        self.sh.open_lab(3, "flow", self.q.get().strip() or "pizza")

    def visible(self):
        f = self.sh.f
        items = [i for i in self.sh.store.menu.to_list()
                 if (f["rest"] == "All Restaurants" or i["rest"] == f["rest"]) and (f["cat"] == "All" or i["cat"] == f["cat"])]
        text = f["q"]
        if text.isdigit():                       # Phase 3: binary search on price
            items = binary_search(merge_sort(items, lambda x: x["price"]), int(text), lambda x: x["price"])
        elif text:                               # Phase 3: linear search
            items = linear_search(items, text)
        s = self.sort.get()
        if s.startswith("Price: Low"):
            items = merge_sort(items, lambda x: x["price"])
        elif s.startswith("Price: High"):
            items = merge_sort(items, lambda x: x["price"], rev=True)
        elif s.startswith("Rating") or s.startswith("Popularity"):
            items = merge_sort(items, lambda x: x["rating"], rev=True)
        elif s.startswith("Name"):
            items = insertion_sort(items, lambda x: x["name"])
        return items

    def render(self):
        self.sh.f["q"], self.sh.f["rest"] = self.q.get().strip(), self.rest.get()
        for c, l in self.cl.items():
            on = c == self.sh.f["cat"]
            l.config(bg="#FFF0E8" if on else WHITE, fg=ORANGE if on else DARK)
        inner = self.grid_area.inner
        for w in inner.winfo_children():
            w.destroy()
        items = self.visible()
        q = self.sh.f["q"]
        algo = "Merge sort + Binary search (price)" if q.isdigit() else "Linear search (text)" if q else "no search text"
        srt = "Insertion sort (name)" if self.sort.get().startswith("Name") else "Merge sort"
        self.info.config(text=f"{len(items)} items found" + (" (showing first 40)" if len(items) > 40 else "") + f"   ·   🔎 {algo}   ·   ↕ {srt}")
        avail = self.grid_area.c.winfo_width()
        if avail < 200:                         # not drawn yet: estimate from the window width
            avail = self.sh.app.root.winfo_width() - 210 - 80
        self.cw_last = avail
        cols = max(2, avail // CARD_WIDTH)
        cw = avail // cols - 16                 # photo width = card width
        ch = max(PHOTO_MIN_H, min(PHOTO_MAX_H, int(cw * PHOTO_RATIO)))
        for c in range(8):
            inner.grid_columnconfigure(c, weight=1 if c < cols else 0, uniform="col" if c < cols else "")
        for n, it in enumerate(items[:40]):
            card = tk.Frame(inner, bg=WHITE, highlightbackground="#E6E6E6", highlightthickness=1)
            card.grid(row=n // cols, column=n % cols, padx=7, pady=7, sticky="nsew")
            tk.Label(card, image=media.photo(media.photo_path(it), cw, ch, radius=10, contain=PHOTO_FULL), bg=WHITE, bd=0).pack()
            tk.Label(card, text=it["name"], font=(F, 11, "bold"), bg=WHITE, anchor="w").pack(fill="x", padx=10, pady=(6, 0))
            tk.Label(card, text=f"{it['rest']} · {it['cat']}", font=(F, 8), fg=GREY, bg=WHITE, anchor="w").pack(fill="x", padx=10)
            row = tk.Frame(card, bg=WHITE)
            row.pack(fill="x", padx=10, pady=4)
            tk.Label(row, text=f"₹{it['price']}", font=(F, 12, "bold"), bg=WHITE).pack(side="left")
            tk.Label(row, text=f"★ {it['rating']}", fg=WHITE, bg=GREEN, font=(F, 8, "bold"), padx=5).pack(side="right")
            b = btn(card, "Add to Cart", None, size=9, pady=4)
            b.config(command=lambda it=it, b=b: self.add(it, b))
            b.pack(fill="x", padx=10, pady=(0, 10))

    def add(self, it, b):
        self.sh.add(it)
        b.config(text="Added ✔")
        b.after(700, lambda: b.winfo_exists() and b.config(text="Add to Cart"))


class CartPage(tk.Frame):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.budget = sh, tk.StringVar(value="400")
        self.left = tk.Frame(self, bg=WHITE)
        self.left.pack(side="left", fill="both", expand=True, padx=12, pady=12)
        self.right = tk.Frame(self, bg=WHITE, width=340)
        self.right.pack(side="right", fill="y", padx=(0, 12), pady=12)
        self.right.pack_propagate(False)
        self.render()

    def render(self):
        for w in self.left.winfo_children() + self.right.winfo_children():
            w.destroy()
        groups = grouped(self.sh.items())
        tk.Label(self.left, text="Your Cart", font=(F, 20, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=12)
        if not groups:
            tk.Label(self.left, text="Your cart is empty 🛒", font=(F, 13), fg=GREY, bg=WHITE).pack(pady=30)
        for i, q in groups:
            r = tk.Frame(self.left, bg=WHITE, highlightbackground="#EEE", highlightthickness=1)
            r.pack(fill="x", padx=16, pady=3)
            tk.Label(r, image=media.photo(media.photo_path(i), 64, 50, radius=8, contain=PHOTO_FULL), bg=WHITE).pack(side="left", padx=6, pady=4)
            tk.Label(r, text=f"{i['name']}\n{i['rest']}", font=(F, 10), justify="left", anchor="w", bg=WHITE, width=24).pack(side="left")
            tk.Label(r, text=f"₹{i['price']}", bg=WHITE, width=7).pack(side="left")
            btn(r, "−", lambda i=i: self.change(i, -1), bg="#EEE", fg=DARK, padx=8, pady=1).pack(side="left")
            tk.Label(r, text=str(q), bg=WHITE, width=3, font=(F, 10, "bold")).pack(side="left")
            btn(r, "+", lambda i=i: self.change(i, 1), bg="#EEE", fg=DARK, padx=8, pady=1).pack(side="left")
            tk.Label(r, text=f"₹{i['price'] * q}", bg=WHITE, width=8, font=(F, 10, "bold")).pack(side="left")
            btn(r, "✕", lambda i=i: self.change(i, -99), bg=WHITE, fg=RED, padx=6, pady=1).pack(side="left")
        btn(self.left, "← Continue Shopping", lambda: self.sh.go("menu"), bg=WHITE, fg=DARK).pack(anchor="w", padx=16, pady=12)

        R = self.right
        sub = sum(i["price"] * q for i, q in groups)
        tk.Label(R, text="Order Summary", font=(F, 13, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=12)
        for a, b, col in (("Subtotal", f"₹{sub}", DARK), ("Delivery Fee", "FREE", GREEN)):
            r = tk.Frame(R, bg=WHITE)
            r.pack(fill="x", padx=16, pady=2)
            tk.Label(r, text=a, bg=WHITE).pack(side="left")
            tk.Label(r, text=b, bg=WHITE, fg=col, font=(F, 10, "bold")).pack(side="right")
        r = tk.Frame(R, bg=WHITE)
        r.pack(fill="x", padx=16, pady=8)
        tk.Label(r, text="Total", font=(F, 13, "bold"), bg=WHITE).pack(side="left")
        tk.Label(r, text=f"₹{sub}", font=(F, 16, "bold"), fg=ORANGE, bg=WHITE).pack(side="right")
        btn(R, "Proceed to Pay  →", self.place, size=12, pady=9).pack(fill="x", padx=16)
        btn(R, "↩ Undo last added (Stack)", self.undo, bg=DARK, size=9).pack(fill="x", padx=16, pady=6)
        tk.Label(R, text="💡 Smart combo under budget (₹)", font=(F, 10, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=(16, 2))
        tk.Entry(R, textvariable=self.budget, width=10, relief="solid", bd=1).pack(anchor="w", padx=16)
        row = tk.Frame(R, bg=WHITE)
        row.pack(anchor="w", padx=16, pady=6)
        for t, m in (("Greedy", "greedy"), ("DP", "dp"), ("Exact", "bt")):
            btn(row, t, lambda m=m: self.combo(m), bg="#EEE", fg=DARK, size=9, pady=3).pack(side="left", padx=2)
        tk.Label(R, text="🎬 Watch the algorithm animate", font=(F, 10, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=(14, 2))
        row2 = tk.Frame(R, bg=WHITE)
        row2.pack(anchor="w", padx=16)
        for t, ph, k, ub in (("Stack", 1, "stack", False), ("Bill", 1, "postfix", False), ("Greedy", 4, "greedy", True), ("DP", 4, "dp", True), ("Exact", 4, "bt", True)):
            btn(row2, t, lambda ph=ph, k=k, ub=ub: self.watch(ph, k, ub), bg=DARK, size=8, pady=3, padx=8).pack(side="left", padx=2)

    def change(self, item, d):
        flat, key = self.sh.items(), (item["rest"], item["name"])
        if d > 0:
            flat.append(item)
        elif d == -99:
            flat = [x for x in flat if (x["rest"], x["name"]) != key]
        else:
            for idx, x in enumerate(flat):
                if (x["rest"], x["name"]) == key:
                    flat.pop(idx)
                    break
        self.sh.set_items(flat)
        self.render()

    def watch(self, phase, key, use_budget):
        self.sh.open_lab(phase, key, self.budget.get().strip() if use_budget else None)

    def undo(self):
        self.sh.cart.pop()
        self.sh.update_badge()
        self.render()

    def place(self):
        groups = grouped(self.sh.items())
        if not groups:
            return messagebox.showinfo("Cart empty", "Add something tasty first!")
        bill = " ".join(f"{i['price']} {q} *" for i, q in groups) + " +" * (len(groups) - 1)
        total = int(eval_postfix(bill))              # Phase 1: stack-based expression evaluation
        Checkout(self.sh, groups, total)

    def combo(self, mode):
        try:
            b = int(self.budget.get())
        except ValueError:
            return messagebox.showerror("Budget", "Enter a whole number")
        f = self.sh.f
        pool = [i for i in self.sh.store.menu.to_list()
                if (f["rest"] == "All Restaurants" or i["rest"] == f["rest"]) and (f["cat"] == "All" or i["cat"] == f["cat"])]
        res = {"greedy": greedy_value, "dp": knapsack, "bt": backtrack_exact}[mode](pool[:14] if mode == "bt" else pool[:40], b)
        if not res:
            return messagebox.showinfo("Combo", "No combo found for this budget.")
        for i in res:
            self.sh.add(i)
        title = {"greedy": "Greedy: best rating per ₹", "dp": "DP knapsack: max rating", "bt": "Backtracking: exact budget"}[mode]
        messagebox.showinfo(title, "\n".join(f"{i['name']} - ₹{i['price']}" for i in res) + f"\n\nTotal ₹{sum(i['price'] for i in res)} (added to cart)")
        self.render()


class TrackPage(tk.Frame):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.sig, self.sel = sh, None, tk.StringVar()
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=24, pady=(16, 4))
        tk.Label(top, text="Track Your Order", font=(F, 20, "bold"), bg=BG).pack(side="left")
        btn(top, "🎬 How the order Queue works", lambda: self.sh.open_lab(1, "queue"), bg=DARK, size=9).pack(side="left", padx=16)
        self.combo = ttk.Combobox(top, textvariable=self.sel, state="readonly", width=14)
        self.combo.pack(side="right")
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.draw(True))
        self.card = tk.Frame(self, bg=WHITE)
        self.card.pack(fill="both", expand=True, padx=24, pady=8)
        self.live()

    def mine(self):
        return [o for o in self.sh.store.orders.to_list() if o["email"] == self.sh.user["email"]]

    def live(self):
        ids = [o["id"] for o in self.mine()][::-1]
        self.combo["values"] = ids
        if ids and self.sel.get() not in ids:
            self.sel.set(ids[0])
        self.draw()

    def draw(self, force=False):
        o = next((o for o in self.mine() if o["id"] == self.sel.get()), None)
        sig = (o["id"], o["stage"], bool(o.get("review")), (o.get("payment") or {}).get("status")) if o else None
        if sig == self.sig and not force:
            return
        self.sig = sig
        for w in self.card.winfo_children():
            w.destroy()
        if not o:
            return tk.Label(self.card, text="No orders yet. Order something from the Menu! 🍕", font=(F, 13), fg=GREY, bg=WHITE).pack(pady=60)
        h = tk.Frame(self.card, bg=WHITE)
        h.pack(fill="x", padx=20, pady=14)
        tk.Label(h, text=f"Order ID: {o['id']}", font=(F, 12, "bold"), bg=WHITE).pack(side="left")
        tk.Label(h, text=STAGES[o["stage"]], bg="#E6F4EA" if o["stage"] == 4 else "#FFF0E8",
                 fg=GREEN if o["stage"] == 4 else ORANGE, font=(F, 10, "bold"), padx=10, pady=2).pack(side="right")
        tk.Label(h, text=f"Placed on: {o['placed']}   ", fg=GREY, bg=WHITE).pack(side="right")
        c = tk.Canvas(self.card, width=800, height=110, bg=WHITE, highlightthickness=0)
        c.pack(pady=6)
        for i in range(4):
            x = 80 + i * 160
            c.create_line(x, 35, x + 160, 35, width=3, fill=GREEN if i < o["stage"] else "#D9D9D9")
        for i in range(5):
            x = 80 + i * 160
            col = GREEN if i < o["stage"] or o["stage"] == 4 else ORANGE if i == o["stage"] else "#D9D9D9"
            c.create_oval(x - 22, 13, x + 22, 57, fill=col, outline="")
            c.create_text(x, 35, text=STAGE_ICONS[i], font=("Segoe UI Emoji", 15), fill=WHITE)
            c.create_text(x, 78, text=STAGES[i], font=(F, 9, "bold"))
        d = tk.Frame(self.card, bg="#FAFAFA", highlightbackground="#EEE", highlightthickness=1)
        d.pack(fill="x", padx=20, pady=10)
        tk.Label(d, text="Order Details", font=(F, 11, "bold"), bg="#FAFAFA").pack(anchor="w", padx=12, pady=6)
        for it in o["items"]:
            r = tk.Frame(d, bg="#FAFAFA")
            r.pack(fill="x", padx=12)
            tk.Label(r, text=f"{it['name']} ({it['rest']})   x{it['qty']}", bg="#FAFAFA").pack(side="left")
            tk.Label(r, text=f"₹{it['price'] * it['qty']}", bg="#FAFAFA").pack(side="right")
        t = tk.Frame(d, bg="#FFF0E8")
        t.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(t, text="Total (Delivery FREE)", fg=ORANGE, bg="#FFF0E8", font=(F, 10, "bold")).pack(side="left", padx=8, pady=6)
        tk.Label(t, text=f"₹{o['total']}", fg=ORANGE, bg="#FFF0E8", font=(F, 14, "bold")).pack(side="right", padx=8)
        tk.Label(d, text="Payment: " + pay_text(o), bg="#FAFAFA", fg=GREY).pack(anchor="w", padx=12, pady=(0, 2))
        dl = o.get("delivery")
        if dl:
            tk.Label(d, text=f"📍 Delivering to {dl['area']}  ·  {dl['hops']} road hop(s)  ·  ETA ~{dl['eta']} min\nRoute: " + " → ".join(dl["route"]),
                     bg="#FAFAFA", fg=DARK, justify="left").pack(anchor="w", padx=12, pady=(0, 8))
        bar = tk.Frame(self.card, bg=WHITE)
        bar.pack(anchor="w", padx=20)
        btn(bar, "🧾 View / Print Bill", lambda: BillWindow(self.sh, o), bg=DARK).pack(side="left", padx=(0, 8))
        if o.get("review"):
            tk.Label(bar, text="Your rating: " + stars(o["review"]["stars"]), fg=GOLD, bg=WHITE, font=(F, 13, "bold")).pack(side="left")
        else:
            btn(bar, "⭐ Rate this order", lambda: ReviewDialog(self.sh, o, lambda: self.draw(True))).pack(side="left")


# ============================================================ CHECKOUT / BILL / REVIEW
def delivery_plan(groups, area):
    """GRAPH + BFS in the real order flow: fewest-road route from each restaurant's area to the customer's area.
    The farthest restaurant in the cart decides the trip.  ETA = 20 min + 8 min per road hop.  (Delivery stays FREE.)"""
    g = Graph()
    for a, b in AREA_EDGES:
        g.add_edge(a, b)
    where = {r[0]: r[1] for r in RESTAURANTS}
    best = [area]
    for i, _ in groups:
        route = g.shortest_path(where.get(i["rest"], area), area) or [area]
        if len(route) >= len(best):
            best = route
    return {"area": area, "route": best, "hops": len(best) - 1, "eta": 20 + 8 * (len(best) - 1)}


class Checkout(tk.Toplevel):
    def __init__(self, sh, groups, total):
        super().__init__(sh)
        self.sh, self.groups, self.total, self.busy = sh, groups, total, False
        self.title("Secure Checkout - FOODIE")
        self.configure(bg=BG)
        center(self, 980, 660)
        self.transient(sh.winfo_toplevel())
        tk.Label(self, text="🔒  Secure Checkout", bg=ORANGE, fg=WHITE, font=(F, 16, "bold"), anchor="w", padx=20, pady=12).pack(fill="x")
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=14)
        left = tk.Frame(body, bg=WHITE, width=340)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="Order Summary", font=(F, 13, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=12)
        for i, q in groups:
            r = tk.Frame(left, bg=WHITE)
            r.pack(fill="x", padx=16, pady=2)
            tk.Label(r, text=f"{i['name']} x{q}", bg=WHITE, anchor="w").pack(side="left")
            tk.Label(r, text=f"₹{i['price'] * q}", bg=WHITE).pack(side="right")
        tk.Frame(left, bg="#E6E6E6", height=1).pack(fill="x", padx=16, pady=10)
        for a, b, col in (("Delivery Fee", "FREE", GREEN),):
            r = tk.Frame(left, bg=WHITE)
            r.pack(fill="x", padx=16)
            tk.Label(r, text=a, bg=WHITE).pack(side="left")
            tk.Label(r, text=b, fg=col, bg=WHITE, font=(F, 10, "bold")).pack(side="right")
        tk.Label(left, text="📍 Deliver to (area)", font=(F, 10, "bold"), bg=WHITE).pack(anchor="w", padx=16, pady=(12, 2))
        self.dest = tk.StringVar(value="Anna Nagar")
        cb = ttk.Combobox(left, textvariable=self.dest, values=sorted({a for e in AREA_EDGES for a in e}), state="readonly", width=24)
        cb.pack(anchor="w", padx=16)
        cb.bind("<<ComboboxSelected>>", lambda e: self.show_route())
        self.route_lbl = tk.Label(left, bg=WHITE, fg=GREY, justify="left", wraplength=300, font=(F, 9))
        self.route_lbl.pack(anchor="w", padx=16, pady=4)
        self.show_route()
        r = tk.Frame(left, bg=WHITE)
        r.pack(fill="x", padx=16, pady=10)
        tk.Label(r, text="Amount to pay", font=(F, 12, "bold"), bg=WHITE).pack(side="left")
        tk.Label(r, text=f"₹{total}", font=(F, 18, "bold"), fg=ORANGE, bg=WHITE).pack(side="right")
        right = tk.Frame(body, bg=WHITE)
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))
        tk.Label(right, text="Choose payment method", font=(F, 13, "bold"), bg=WHITE).pack(anchor="w", padx=18, pady=12)
        self.method = tk.StringVar(value="PhonePe")
        row = tk.Frame(right, bg=WHITE)
        row.pack(fill="x", padx=18)
        for k, (label, _, color) in METHODS.items():
            tk.Radiobutton(row, text=label, variable=self.method, value=k, indicatoron=False, command=self.render_method,
                           bg=WHITE, selectcolor="#FFE6DA", fg=DARK, font=(F, 11, "bold"), padx=14, pady=10, relief="solid", bd=1,
                           cursor="hand2").pack(side="left", padx=(0, 8))
        self.area = tk.Frame(right, bg=WHITE)
        self.area.pack(fill="both", expand=True, padx=18, pady=12)
        self.render_method()
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def show_route(self):                                   # Graph + BFS (Phase 2) shown live at checkout
        d = delivery_plan(self.groups, self.dest.get())
        self.route_lbl.config(text="Route: " + " → ".join(d["route"]) + f"\n{d['hops']} road hop(s)  ·  ETA ~{d['eta']} min")

    def cancel(self):
        if not self.busy:
            self.destroy()

    def render_method(self):
        for w in self.area.winfo_children():
            w.destroy()
        m = self.method.get()
        A = self.area
        if m == "COD":
            tk.Label(A, text="💵", font=("Segoe UI Emoji", 54), bg=WHITE).pack(pady=(30, 6))
            tk.Label(A, text=f"Pay ₹{self.total} in cash when your order arrives.\nDelivery is FREE. Your bill is generated now and\nmarked as paid after the cash is collected.",
                     font=(F, 11), bg=WHITE, justify="center").pack(pady=10)
            self.status = tk.Label(A, text="", bg=WHITE)
            self.status.pack()
            btn(A, "Confirm Order (Cash on Delivery)", lambda: self.complete("Pending", ""), bg=GREEN, size=12, pady=10).pack(pady=14)
            return
        color = METHODS[m][2]
        ref = "FOODIE" + str(int(time.time()))[-6:]
        link = billing.upi_link(self.total, ref)
        tk.Label(A, text=f"Scan with {'PhonePe' if m == 'PhonePe' else 'Google Pay'} (or any UPI app) and pay ₹{self.total}",
                 font=(F, 11, "bold"), fg=color, bg=WHITE).pack()
        try:
            self.qr_img = media.from_pil(billing.qr_image(link, 230))
            tk.Label(A, image=self.qr_img, bg=WHITE, bd=1, relief="solid").pack(pady=8)
        except ImportError:
            tk.Label(A, text="QR library missing.\nRun:  pip install qrcode", fg=RED, bg=WHITE, font=(F, 12)).pack(pady=30)
        tk.Label(A, text=f"UPI ID: {billing.UPI_ID}   ·   Amount: ₹{self.total}.00", font=(F, 9), fg=GREY, bg=WHITE).pack()
        tk.Label(A, text="After paying, enter the 12-digit UPI transaction / UTR number shown in your app:", bg=WHITE, font=(F, 9)).pack(pady=(10, 2))
        self.txn = tk.Entry(A, font=(F, 13), width=22, justify="center", relief="solid", bd=1)
        self.txn.pack(ipady=5)
        self.txn.bind("<Return>", lambda e: self.verify())
        self.vb = btn(A, "Verify Payment", self.verify, bg=color, size=12, pady=9)
        self.vb.pack(pady=10)
        self.status = tk.Label(A, text="", bg=WHITE, font=(F, 10, "bold"))
        self.status.pack()

    def verify(self):
        txn = self.txn.get().strip()
        if not (txn.isdigit() and len(txn) == 12):
            return self.status.config(text="Enter the 12-digit UPI transaction / UTR number", fg=RED)
        if txn in self.sh.store.used_txns():
            return self.status.config(text="This transaction ID was already used for another order", fg=RED)
        self.busy = True
        self.vb.config(state="disabled")
        self.status.config(text="⏳ Verifying payment...", fg=GREY)
        root = self.winfo_toplevel()
        root.after(1800, lambda: self.winfo_exists() and self.complete("Paid", txn))

    def complete(self, status, txn):
        pay = {"method": METHODS[self.method.get()][1], "status": status, "txn": txn,
               "time": datetime.now().strftime("%d %b %Y, %I:%M %p") if status == "Paid" else ""}
        o = self.sh.store.place(self.sh.user, self.groups, self.total, pay, delivery_plan(self.groups, self.dest.get()))
        self.sh.set_items([])
        sh = self.sh
        self.destroy()
        BillWindow(sh, o, after=lambda: ReviewDialog(sh, o, lambda: sh.go("track")))


class BillWindow(tk.Toplevel):
    def __init__(self, parent, order, after=None):
        super().__init__(parent)
        self.o, self.after_cb = order, after
        self.title("Bill - " + order["id"])
        self.configure(bg="#DADADA")
        center(self, 470, 790)
        self.transient(parent.winfo_toplevel())
        self.path = billing.save_bill(order)
        paper = tk.Frame(self, bg=WHITE, highlightbackground="#BBB", highlightthickness=1)
        paper.pack(fill="both", expand=True, padx=18, pady=(16, 8))
        paid = (order.get("payment") or {}).get("status") == "Paid"
        tk.Label(paper, text="✔ PAYMENT VERIFIED" if paid else "🕒 PAY ON DELIVERY", bg=WHITE, fg=GREEN if paid else ORANGE,
                 font=(F, 11, "bold")).pack(pady=(10, 0))
        txt = tk.Text(paper, font=("Consolas", 10), bg=WHITE, relief="flat", wrap="none", height=38, width=46)
        txt.insert("1.0", billing.make_bill(order))
        txt.config(state="disabled")
        txt.pack(padx=10, pady=8)
        bar = tk.Frame(self, bg="#DADADA")
        bar.pack(pady=(0, 14))
        btn(bar, "🖨 Print Bill", self.print, bg=DARK).pack(side="left", padx=6)
        btn(bar, "Continue ›" if after else "Close", self.done, bg=ORANGE).pack(side="left", padx=6)
        self.protocol("WM_DELETE_WINDOW", self.done)

    def print(self):
        ok = billing.print_file(self.path)
        messagebox.showinfo("Print", "Sent to your default printer." if ok else f"Bill opened - press Ctrl+P to print.\nSaved at:\n{self.path}", parent=self)

    def done(self):
        cb = self.after_cb
        self.destroy()
        if cb:
            cb()


class ReviewDialog(tk.Toplevel):
    WORDS = ["Tap a star to rate", "Poor", "Fair", "Good", "Very good", "Excellent!"]

    def __init__(self, sh, order, on_close):
        super().__init__(sh)
        self.sh, self.o, self.on_close, self.n = sh, order, on_close, 0
        self.title("Rate your order")
        self.configure(bg=WHITE)
        center(self, 480, 430)
        self.transient(sh.winfo_toplevel())
        tk.Label(self, text="How was your experience?", font=(F, 17, "bold"), bg=WHITE).pack(pady=(24, 2))
        tk.Label(self, text=f"Order {order['id']} · thank you for ordering with FOODIE", fg=GREY, bg=WHITE).pack()
        row = tk.Frame(self, bg=WHITE)
        row.pack(pady=14)
        self.st = []
        for i in range(5):
            l = tk.Label(row, text="☆", font=(F, 36), fg=GOLD, bg=WHITE, cursor="hand2")
            l.pack(side="left", padx=3)
            l.bind("<Button-1>", lambda e, i=i: self.set(i + 1))
            l.bind("<Enter>", lambda e, i=i: self.paint(i + 1))
            l.bind("<Leave>", lambda e: self.paint(self.n))
            self.st.append(l)
        self.word = tk.Label(self, text=self.WORDS[0], font=(F, 11, "bold"), fg=ORANGE, bg=WHITE)
        self.word.pack()
        tk.Label(self, text="Tell us more (optional)", bg=WHITE, anchor="w", font=(F, 9, "bold")).pack(fill="x", padx=40, pady=(14, 2))
        self.txt = tk.Text(self, height=4, width=44, font=(F, 10), relief="solid", bd=1)
        self.txt.pack(padx=40)
        bar = tk.Frame(self, bg=WHITE)
        bar.pack(pady=16)
        btn(bar, "Submit Review", self.submit, size=11, pady=8).pack(side="left", padx=6)
        btn(bar, "Skip", self.close, bg="#EEE", fg=DARK, size=11, pady=8).pack(side="left", padx=6)
        self.protocol("WM_DELETE_WINDOW", self.close)

    def paint(self, n):
        for i, l in enumerate(self.st):
            l.config(text="★" if i < n else "☆")
        self.word.config(text=self.WORDS[n])

    def set(self, n):
        self.n = n
        self.paint(n)

    def submit(self):
        if not self.n:
            return messagebox.showinfo("Rating", "Please tap 1 to 5 stars.", parent=self)
        self.sh.store.set_review(self.o, self.n, self.txt.get("1.0", "end").strip())
        messagebox.showinfo("Thank you!", "Your review and bill have been sent to the restaurant admin.", parent=self)
        self.close()

    def close(self):
        cb = self.on_close
        self.destroy()
        if cb:
            cb()


# ============================================================ ADMIN
class AdminShell(tk.Frame):
    def __init__(self, app):
        super().__init__(app.root, bg=BG)
        self.app, self.store, self.page = app, app.store, None
        side = tk.Frame(self, bg=DARK, width=230)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="ADMIN PANEL", fg=WHITE, bg=DARK, font=(F, 13, "bold")).pack(pady=20)
        self.nav = {}
        for key, label in (("dash", "📊  Dashboard"), ("food", "🍽  Food Management"), ("orders", "🧾  Orders"),
                           ("reviews", "⭐  Reviews & Bills"), ("dsa", "🧠  DSA Lab")):
            l = tk.Label(side, text=label, fg=WHITE, bg=DARK, anchor="w", padx=18, pady=10, cursor="hand2", font=(F, 11))
            l.pack(fill="x")
            l.bind("<Button-1>", lambda e, k=key: self.go(k))
            self.nav[key] = l
        lo = tk.Label(side, text="⎋  Logout", fg=WHITE, bg=DARK, anchor="w", padx=18, pady=10, cursor="hand2", font=(F, 11))
        lo.pack(fill="x")
        lo.bind("<Button-1>", lambda e: app.logout())
        self.clock = tk.Label(side, fg="#9AA4B5", bg=DARK, font=("Consolas", 10))
        self.clock.pack(side="bottom", pady=14)
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(side="left", fill="both", expand=True)
        self.go("dash")

    def open_lab(self, phase, key, param=None):
        self.go("dsa")
        self.page.jump(phase, key, param)

    def go(self, key):
        if self.page:
            self.page.destroy()
        for k, l in self.nav.items():
            l.config(bg="#2B3648" if k == key else DARK)
        self.page = {"dash": AdminDash, "food": AdminFood, "orders": AdminOrders, "reviews": AdminReviews, "dsa": AdminDSA}[key](self.body, self)
        self.page.pack(fill="both", expand=True, padx=16, pady=12)

    def live(self):
        self.clock.config(text=datetime.now().strftime("%d %b %Y  %H:%M:%S"))
        if hasattr(self.page, "live"):
            self.page.live()


def card(parent, bg=WHITE):
    return tk.Frame(parent, bg=bg, highlightbackground="#E6E6E6", highlightthickness=1)


def refill(tree, rows, sig_holder):
    """Refill a Treeview but keep the selected row."""
    sel = tree.selection()
    tree.delete(*tree.get_children())
    for iid, vals in rows:
        tree.insert("", "end", iid=iid, values=vals)
    if sel and tree.exists(sel[0]):
        tree.selection_set(sel[0])


class AdminDash(tk.Frame):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.sig = sh, None
        tk.Label(self, text="Dashboard", font=(F, 20, "bold"), bg=BG).pack(anchor="w")
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", pady=8)
        self.stat = {}
        for k in ("Total Orders", "Total Customers", "Total Revenue", "Pending Orders", "Avg Rating"):
            c = card(row)
            c.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(c, text=k, bg=WHITE, fg=GREY).pack(anchor="w", padx=12, pady=(8, 0))
            self.stat[k] = tk.Label(c, font=(F, 22, "bold"), bg=WHITE)
            self.stat[k].pack(anchor="w", padx=12, pady=(0, 8))
        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="both", expand=True)
        cc = card(bottom)
        cc.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(cc, text="Orders Overview (last 7 days)", font=(F, 11, "bold"), bg=WHITE).pack(anchor="w", padx=12, pady=8)
        self.cv = tk.Canvas(cc, width=520, height=260, bg=WHITE, highlightthickness=0)
        self.cv.pack(padx=8, pady=4)
        rc = card(bottom)
        rc.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(rc, text="Recent Orders", font=(F, 11, "bold"), bg=WHITE).pack(anchor="w", padx=12, pady=8)
        self.tree = make_tree(rc, ("Order", "Customer", "Amount", "Status"), (70, 90, 70, 110), 10)
        self.tree.pack(fill="both", expand=True, padx=8, pady=4)
        self.live()

    def live(self):
        st = self.sh.store
        orders = st.orders.to_list()
        rated = [o["review"]["stars"] for o in orders if o.get("review")]
        self.stat["Total Orders"].config(text=str(len(orders)))
        self.stat["Total Customers"].config(text=str(sum(u["role"] == "customer" for u in st.users)))
        self.stat["Total Revenue"].config(text=f"₹{sum(o['total'] for o in orders)}")
        self.stat["Pending Orders"].config(text=str(sum(o["stage"] < 4 for o in orders)))
        self.stat["Avg Rating"].config(text=f"{sum(rated) / len(rated):.1f} ★" if rated else "—")
        sig = tuple((o["id"], o["stage"]) for o in orders)
        if sig == self.sig:
            return
        self.sig = sig
        self.tree.delete(*self.tree.get_children())
        for o in orders[::-1][:8]:
            self.tree.insert("", "end", values=(o["id"], o["user"], f"₹{o['total']}", STAGES[o["stage"]]))
        days = [(datetime.now() - timedelta(days=6 - i)).date() for i in range(7)]
        counts = [sum(datetime.fromtimestamp(o["t"]).date() == d for o in orders) for d in days]
        cv, W, H, top = self.cv, 520, 260, max(5, max(counts) + 1)
        cv.delete("all")
        for g in range(5):
            y = 20 + g * (H - 60) / 4
            cv.create_line(40, y, W - 10, y, fill="#EEE")
            cv.create_text(28, y, text=str(round(top - g * top / 4)), fill=GREY, font=(F, 8))
        pts = []
        for i, c in enumerate(counts):
            x, y = 50 + i * (W - 80) / 6, 20 + (H - 60) * (1 - c / top)
            pts += [x, y]
            cv.create_text(x, H - 20, text=days[i].strftime("%a"), fill=GREY, font=(F, 8))
        cv.create_line(*pts, fill="#1E88E5", width=2)
        for i in range(0, len(pts), 2):
            cv.create_oval(pts[i] - 4, pts[i + 1] - 4, pts[i] + 4, pts[i + 1] + 4, fill="#1E88E5", outline=WHITE)


class AdminOrders(tk.Frame):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.sig = sh, None
        tk.Label(self, text="Orders", font=(F, 20, "bold"), bg=BG).pack(anchor="w")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=8)
        btn(bar, "✅ Accept Next Order (Queue / FIFO)", self.accept).pack(side="left")
        btn(bar, "🧾 View Bill", self.view_bill, bg=DARK).pack(side="left", padx=8)
        btn(bar, "💵 Cash Collected", self.cash, bg=GREEN).pack(side="left")
        btn(bar, "🎬 Watch Queue", lambda: self.sh.open_lab(1, "queue"), bg=DARK).pack(side="left", padx=8)
        self.auto = tk.BooleanVar(value=sh.store.auto)
        tk.Checkbutton(bar, text="Auto-accept new orders", variable=self.auto, bg=BG, command=self.set_auto).pack(side="left", padx=12)
        self.qlbl = tk.Label(bar, bg=BG, fg=GREY)
        self.qlbl.pack(side="right")
        self.tree = make_tree(self, ("Order", "Customer", "Items", "Amount", "Payment", "Status"), (80, 100, 330, 80, 230, 130), 18)
        self.tree.pack(fill="both", expand=True)
        self.live()

    def set_auto(self):
        self.sh.store.auto = self.auto.get()

    def accept(self):
        if not self.sh.store.accept_next():
            messagebox.showinfo("Queue", "No pending orders.")

    def selected(self):
        s = self.tree.selection()
        o = next((o for o in self.sh.store.orders.to_list() if s and o["id"] == s[0]), None)
        if not o:
            messagebox.showinfo("Select", "Click an order row first.")
        return o

    def view_bill(self):
        o = self.selected()
        if o:
            BillWindow(self, o)

    def cash(self):
        o = self.selected()
        if o:
            if (o.get("payment") or {}).get("status") == "Paid":
                return messagebox.showinfo("Payment", "This order is already paid.")
            self.sh.store.cash_collected(o)
            self.sig = None

    def live(self):
        st = self.sh.store
        self.qlbl.config(text=f"Waiting in queue: {st.pending.size}   ({', '.join(o['id'] for o in st.pending.to_list())})")
        orders = st.orders.to_list()
        sig = tuple((o["id"], o["stage"], (o.get("payment") or {}).get("status")) for o in orders)
        if sig == self.sig:
            return
        self.sig = sig
        refill(self.tree, [(o["id"], (o["id"], o["user"], ", ".join(f"{i['name']} x{i['qty']}" for i in o["items"]),
                                      f"₹{o['total']}", pay_text(o), STAGES[o["stage"]])) for o in orders[::-1]], None)


class AdminReviews(tk.Frame):
    """Bills and customer reviews received by the admin."""
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh, self.sig = sh, None
        tk.Label(self, text="Reviews & Bills", font=(F, 20, "bold"), bg=BG).pack(anchor="w")
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", pady=8)
        self.stat = {}
        for k in ("Average Rating", "Total Reviews", "Bills Received", "Amount Collected"):
            c = card(row)
            c.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(c, text=k, bg=WHITE, fg=GREY).pack(anchor="w", padx=12, pady=(8, 0))
            self.stat[k] = tk.Label(c, font=(F, 22, "bold"), bg=WHITE)
            self.stat[k].pack(anchor="w", padx=12, pady=(0, 8))
        btn(self, "🧾 View / Print Selected Bill", self.view, bg=DARK).pack(anchor="w", pady=6)
        self.tree = make_tree(self, ("Order", "Customer", "Amount", "Payment", "Rating", "Comment"), (80, 100, 80, 210, 110, 380), 18)
        self.tree.pack(fill="both", expand=True)
        self.live()

    def view(self):
        s = self.tree.selection()
        o = next((o for o in self.sh.store.orders.to_list() if s and o["id"] == s[0]), None)
        if o:
            BillWindow(self, o)
        else:
            messagebox.showinfo("Select", "Click a row first.")

    def live(self):
        orders = self.sh.store.orders.to_list()
        sig = tuple((o["id"], bool(o.get("review")), (o.get("payment") or {}).get("status")) for o in orders)
        if sig == self.sig:
            return
        self.sig = sig
        rated = [o["review"]["stars"] for o in orders if o.get("review")]
        self.stat["Average Rating"].config(text=f"{sum(rated) / len(rated):.1f} ★" if rated else "—")
        self.stat["Total Reviews"].config(text=str(len(rated)))
        self.stat["Bills Received"].config(text=str(len(orders)))
        self.stat["Amount Collected"].config(text=f"₹{sum(o['total'] for o in orders if (o.get('payment') or {}).get('status') == 'Paid')}")
        refill(self.tree, [(o["id"], (o["id"], o["user"], f"₹{o['total']}", pay_text(o),
                                      stars(o["review"]["stars"]) if o.get("review") else "—",
                                      o["review"]["comment"] if o.get("review") else "")) for o in orders[::-1]], None)


class AdminFood(tk.Frame):
    def __init__(self, parent, sh):
        super().__init__(parent, bg=BG)
        self.sh = sh
        tk.Label(self, text="Food Management (Linked List)", font=(F, 20, "bold"), bg=BG).pack(anchor="w")
        form = tk.Frame(self, bg=BG)
        form.pack(fill="x", pady=8)
        self.r = ttk.Combobox(form, values=[r[0] for r in RESTAURANTS], state="readonly", width=18)
        self.c = ttk.Combobox(form, values=CATEGORIES, state="readonly", width=12)
        self.n, self.p = tk.Entry(form, width=22), tk.Entry(form, width=8)
        for w in (self.r, self.c, self.n, self.p):
            w.pack(side="left", padx=4)
        tk.Label(form, text="(restaurant, category, name, price)", fg=GREY, bg=BG).pack(side="left")
        btn(form, "Add", self.add, bg=GREEN, size=9).pack(side="left", padx=6)
        btn(form, "Delete selected", self.delete, bg=RED, size=9).pack(side="left")
        btn(form, "🎬 Watch Linked List", lambda: self.sh.open_lab(1, "ll"), bg=DARK, size=9).pack(side="left", padx=8)
        self.tree = make_tree(self, ("Item", "Restaurant", "Category", "Price", "Rating"), (220, 160, 110, 80, 80), 20)
        self.tree.pack(fill="both", expand=True)
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i in self.sh.store.menu.to_list():
            self.tree.insert("", "end", values=(i["name"], i["rest"], i["cat"], i["price"], i["rating"]))

    def add(self):
        try:
            item = {"rest": self.r.get(), "cat": self.c.get(), "name": self.n.get().strip(), "price": int(self.p.get()),
                    "rating": 4.0, "area": next(x[1] for x in RESTAURANTS if x[0] == self.r.get())}
        except (ValueError, StopIteration):
            return messagebox.showerror("Error", "Fill all fields (price = number).")
        if not item["name"] or not item["cat"]:
            return messagebox.showerror("Error", "Fill all fields.")
        self.sh.store.menu.insert(item)
        self.sh.store.save_menu()
        self.refresh()

    def delete(self):
        s = self.tree.selection()
        if s:
            name, rest = self.tree.item(s[0])["values"][:2]
            self.sh.store.menu.delete(lambda i: i["name"] == str(name) and i["rest"] == str(rest))
            self.sh.store.save_menu()
            self.refresh()


class AdminDSA(DSALab):
    """Admin > DSA Lab: the same animated lab as the customer tab (see lab.py), on the shop's real data."""


# ============================================================ APP
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("FOODIE - Online Food Order Management System")
        self.root.geometry("1280x760")
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Treeview", rowheight=28, font=(F, 10))
        s.configure("Treeview.Heading", font=(F, 10, "bold"))
        self.store, self.user, self.page = Store(), None, None
        self.logout()
        self.loop()
        self.root.mainloop()

    def swap(self, page):
        if self.page:
            self.page.destroy()
        self.page = page
        page.pack(fill="both", expand=True)

    def logout(self):
        self.user = None
        self.swap(LoginPage(self))

    def enter(self, user):
        self.user = user
        self.swap(AdminShell(self) if user["role"] == "admin" else Shell(self))

    def loop(self):
        self.store.tick()
        if hasattr(self.page, "live"):
            self.page.live()
        self.root.after(1000, self.loop)


if __name__ == "__main__":
    App()
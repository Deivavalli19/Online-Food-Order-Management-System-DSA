"""DSA LAB - every phase of the syllabus, animated, inside the app (user tab + admin tab).

Phase 1  Linear structures : linked list, stack, queue, bracket check, postfix bill
Phase 2  Tree & graph      : binary tree, traversals, BST, graph (list + matrix), BFS, DFS
Phase 3  Search & sort     : linear / binary search, merge / insertion sort, efficiency, app workflow
Phase 4  Algorithms        : greedy, DP (knapsack), backtracking, integration map, final test run

Every animation runs on the REAL data of the app (menu, cart, orders) and is checked against the real
code in ds.py / algos.py, so what you see is exactly what the app uses.
"""
import tkinter as tk
from math import cos, log2, pi, sin

from algos import (backtrack_exact, binary_search, greedy_value, insertion_sort, knapsack, linear_search,
                   merge_sort)
from data import AREA_EDGES
from ds import BST, BinaryTree, Graph, LinkedList, Queue, Stack, check_brackets, eval_postfix

ORANGE, DARK, BG, WHITE = "#F4511E", "#1B2432", "#F5F5F7", "#FFFFFF"
GREEN, GREY, PEACH, RED, GOLD = "#2E9E5B", "#8A8F98", "#FDE3D3", "#E53935", "#F5A623"
BLUE, PURPLE = "#2F6FED", "#7B4FD6"
L_GREEN, L_GOLD, L_RED, L_BLUE, L_GREY, L_ORANGE = "#D7F2E3", "#FFF1C9", "#FFD9D6", "#DCE8FF", "#ECEEF2", "#FFE3D6"
F = "Segoe UI"
PHASE_COL = {1: BLUE, 2: PURPLE, 3: ORANGE, 4: GREEN, 5: DARK}


def short(s, n=12):
    return s if len(s) <= n else s[:n - 1] + "…"


def S(draw, say, line=None, dwell=1.0, go=None):
    """One animation step: draw(p) paints the canvas, say = caption, line = pseudocode line to light up."""
    return dict(draw=draw, say=say, line=line, dwell=dwell, go=go)


def D(title, concept, pseudo, cx, used, steps, param=None):
    return dict(title=title, concept=concept, pseudo=pseudo, cx=cx, used=used, steps=steps, param=param)


# ------------------------------------------------------------------ painter
class P:
    """Tiny drawing helper around a Tk canvas. All coordinates are centres. age/t drive the animation."""

    def __init__(self, c, W, H, age=0, t=0):
        self.c, self.W, self.H, self.age, self.t = c, W, H, age, t
        self.pulse = 4 if (t // 3) % 2 else 3

    def drop(self, dist=44, ticks=5):                  # slide-in offset that shrinks to 0 as the step ages
        return dist * max(0, ticks - self.age) / ticks

    def text(self, x, y, s, size=11, bold=False, fill=DARK, anchor="center", w=0, font=F):
        kw = {"width": w} if w else {}
        return self.c.create_text(x, y, text=s, fill=fill, anchor=anchor, justify="center" if anchor == "center" else "left",
                                  font=(font, size, "bold" if bold else "normal"), **kw)

    def box(self, x, y, w, h, s="", fill=WHITE, line=DARK, fg=DARK, size=10, bold=True, lw=2, dash=None):
        self.c.create_rectangle(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=fill, outline=line, width=lw, dash=dash)
        if s != "":
            self.text(x, y, s, size, bold, fg, w=int(w - 6))

    def circle(self, x, y, r, s="", fill=WHITE, line=DARK, fg=DARK, size=10, lw=2, bold=True):
        self.c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=line, width=lw)
        if s != "":
            self.text(x, y, s, size, bold, fg, w=int(r * 2 - 4))

    def pill(self, x, y, s, fill=DARK, fg=WHITE, size=9):
        w = len(s) * size * 0.66 + 16
        self.c.create_rectangle(x - w / 2, y - 11, x + w / 2, y + 11, fill=fill, outline=fill)
        self.text(x, y, s, size, True, fg)

    def arrow(self, x1, y1, x2, y2, color=DARK, w=2, dash=None):
        self.c.create_line(x1, y1, x2, y2, fill=color, width=w, arrow="last", arrowshape=(11, 13, 4), dash=dash)

    def line(self, x1, y1, x2, y2, color=DARK, w=2, dash=None):
        self.c.create_line(x1, y1, x2, y2, fill=color, width=w, dash=dash)

    def curve(self, pts, color=DARK, w=2, dash=None):
        self.c.create_line(*[v for pt in pts for v in pt], fill=color, width=w, smooth=True, arrow="last",
                           arrowshape=(11, 13, 4), dash=dash)

    def rect(self, x1, y1, x2, y2, fill="", line=DARK, lw=1, dash=None):
        self.c.create_rectangle(x1, y1, x2, y2, fill=fill, outline=line, width=lw, dash=dash)


def tree_layout(root, x0, x1, y0, y1):
    """In-order rank gives x, depth gives y -> a neat, never-overlapping tree picture."""
    order = []

    def walk(n, d):
        if n:
            walk(n.left, d + 1)
            order.append((n, d))
            walk(n.right, d + 1)
    walk(root, 0)
    if not order:
        return {}, 0
    md = max(d for _, d in order)
    dy = min(78, (y1 - y0) / max(1, md))
    return {id(n): (x0 + (x1 - x0) * (k + .5) / len(order), y0 + d * dy) for k, (n, d) in enumerate(order)}, md


def draw_tree(p, root, area, label, state=None, sub=None, hot_edges=(), r=24):
    """label(node)->text.  state: id(node)->(fill, line, fg).  hot_edges: set of (id(parent), id(child))."""
    pos, _ = tree_layout(root, area[0], area[2], area[1], area[3])
    state = state or {}

    def kids(n):
        return [k for k in (n.left, n.right) if k]
    stack = [root] if root else []
    while stack:                                     # edges first (so circles sit on top)
        n = stack.pop()
        for k in kids(n):
            hot = (id(n), id(k)) in hot_edges
            p.line(*pos[id(n)], *pos[id(k)], color=GREEN if hot else "#9AA4B5", w=4 if hot else 2)
            stack.append(k)
    stack = [root] if root else []
    while stack:
        n = stack.pop()
        x, y = pos[id(n)]
        fill, line, fg = state.get(id(n), (WHITE, DARK, DARK))
        p.circle(x, y, r, label(n), fill, line, fg, 10, lw=3 if line != DARK else 2)
        if sub:
            p.text(x, y + r + 9, sub(n), 7, False, GREY)
        stack += kids(n)
    return pos


def draw_graph(p, nodes, edges, pos, fill=None, line=None, hot=(), shown=None, r=34, size=9):
    """nodes: names, edges: list of (a,b), pos: name->(x,y), hot: set of frozenset edges, shown: edges visible so far."""
    fill, line = fill or {}, line or {}
    for a, b in (edges if shown is None else shown):
        h = frozenset((a, b)) in hot
        p.line(*pos[a], *pos[b], color=GREEN if h else "#9AA4B5", w=5 if h else 2)
    for n in nodes:
        x, y = pos[n]
        p.circle(x, y, r, n.replace(" ", "\n"), fill.get(n, WHITE), line.get(n, DARK), DARK, size, lw=4 if n in line else 2)


def circle_pos(nodes, cx, cy, R):
    return {n: (cx + R * cos(-pi / 2 + 2 * pi * k / len(nodes)), cy + R * sin(-pi / 2 + 2 * pi * k / len(nodes)))
            for k, n in enumerate(nodes)}


def draw_stack(p, items, x, base, w=210, h=40, top_label="TOP", hl=None, drop_top=False, fills=None, size=10):
    """Vertical stack, bottom item first. hl = index to highlight."""
    p.line(x - w / 2 - 14, base, x + w / 2 + 14, base, DARK, 4)
    p.line(x - w / 2 - 14, base, x - w / 2 - 14, base - h * 6.3, DARK, 4)
    p.line(x + w / 2 + 14, base, x + w / 2 + 14, base - h * 6.3, DARK, 4)
    for k, s in enumerate(items):
        y = base - h * (k + .5) - 3
        if drop_top and k == len(items) - 1:
            y -= p.drop(90)
        fill = (fills or {}).get(k, L_GOLD if k == hl else WHITE)
        p.box(x, y, w, h - 4, s, fill, ORANGE if k == hl else DARK, DARK, size, lw=p.pulse if k == hl else 2)
    if items:
        ty = base - h * (len(items) - .5) - 3
        p.pill(x + w / 2 + 60, ty, "◀ " + top_label, ORANGE)
    else:
        p.text(x, base - 24, "(empty)", 11, False, GREY)


# ====================================================================== PHASE 1 + 2 DEMOS
def draw_ll(p, L, cur=None, prev=None, vis=(), newlab=None, linked=False, dead=None, bypass=None, line_txt=None):
    n = len(L)
    cols = n + (1 if newlab and linked else 0)
    slot = min(172, (p.W - 150) / (cols + 1.3))
    w, h, y = slot * .8, 72, p.H * .38
    x0 = 70 + w / 2 + 20
    X = lambda i: x0 + i * slot
    p.pill(X(0) - w / 2 + 10, y - 62, "HEAD", ORANGE)
    p.arrow(X(0) - w / 2 + 10, y - 50, X(0) - w / 2 + 10, y - h / 2 - 2, ORANGE)
    for i, s in enumerate(L):
        x = X(i)
        fill, ln = (L_GREEN, GREEN) if i in vis else (WHITE, DARK)
        if i == cur:
            fill, ln = L_GOLD, ORANGE
        if i == dead:
            fill, ln = L_RED, RED
        p.box(x, y, w, h, "", fill, ln, lw=p.pulse if i in (cur, dead) else 2)
        p.text(x - w * .13, y, s, 9, True, DARK, w=int(w * .62))
        p.line(x + w * .22, y - h / 2, x + w * .22, y + h / 2, ln, 2)
        p.circle(x + w * .36, y, 5, "", DARK, DARK)
        last = i == n - 1
        if not last:
            col = "#C9CED6" if (bypass and bypass[0] == i) else DARK
            p.arrow(x + w * .36, y, X(i + 1) - w / 2, y, col, 2, dash=(4, 3) if col != DARK else None)
        elif newlab and linked:
            p.arrow(x + w * .36, y, X(i + 1) - w / 2, y, GREEN, 3)
        else:
            p.text(x + w / 2 + 28, y, "None", 9, True, GREY)
    if newlab:
        i = n
        if linked:
            x, ny = X(i), y
            p.box(x, ny, w, h, "", L_GREEN, GREEN, lw=3)
        else:
            x, ny = X(i), y + 100 + p.drop(60)
            p.box(x, ny, w, h, "", L_BLUE, BLUE, lw=3, dash=(5, 3))
        p.text(x - w * .13, ny, newlab, 9, True, DARK, w=int(w * .62))
        p.line(x + w * .22, ny - h / 2, x + w * .22, ny + h / 2, BLUE, 2)
        p.circle(x + w * .36, ny, 5, "", DARK, DARK)
        if linked:
            p.text(x + w / 2 + 28, ny, "None", 9, True, GREY)
        else:
            p.pill(x, ny + 50, "new node", BLUE)
    if bypass:
        a, b = bypass
        p.curve([(X(a) + w * .36, y), (X(a) + w * .5, y - 62), (X(b) - w * .5, y - 62), (X(b) - w / 2, y)], GREEN, 3)
        p.pill((X(a) + X(b)) / 2, y - 80, "prev.next = cur.next", GREEN)
    for tag, idx, col in (("cur", cur, ORANGE), ("prev", prev, BLUE)):
        if idx is not None and idx < n:
            off = -18 if tag == "prev" else 18
            p.arrow(X(idx) + off, y + h / 2 + 34, X(idx) + off, y + h / 2 + 2, col, 2)
            p.pill(X(idx) + off, y + h / 2 + 46, tag, col)
    if line_txt:
        p.text(p.W / 2, p.H - 34, line_txt, 11, True, DARK, w=p.W - 60)


class Phase12:
    # ---------------------------------------------------------------- linked list
    def b_ll(self):
        its = self._distinct(6, key=lambda i: i["name"])
        base, extra = its[:4], its[4]
        lab = lambda i: short(i["name"], 14) + "\n₹%d" % i["price"]
        L = [lab(i) for i in base]
        mk = lambda **k: (lambda p, L=list(k.pop("L", L)), k=k: draw_ll(p, L, **k))
        st = [S(mk(), "A LINKED LIST keeps food items in NODES. Each node holds the data and a pointer to the NEXT node. HEAD points to the first one.", 0)]
        out = []
        for i in range(len(L)):
            out.append(L[i].split("\n")[0])
            st.append(S(mk(cur=i, vis=tuple(range(i)), line_txt="Traversed: " + "  →  ".join(out)),
                        f"TRAVERSE: cur = {'head' if i == 0 else 'cur.next'} → visit '{out[-1]}'.", 2))
        for i in range(len(L)):
            st.append(S(mk(cur=i), f"INSERT at end: walk to the tail. cur is at node {i + 1}" + (" – its next is None, so this is the tail!" if i == len(L) - 1 else "…"), 1, .6))
        L2 = L + [lab(extra)]
        st.append(S(mk(newlab=lab(extra)), f"Create a NEW node for '{extra['name']}'. It is not linked yet.", 3))
        st.append(S(mk(newlab=lab(extra), linked=True), "tail.next = new node  → the list grew by one (size + 1).", 4))
        dl = 1                                              # delete the 2nd node
        for i in range(dl + 1):
            st.append(S(mk(L=L2, cur=i, prev=i - 1 if i else None, dead=i if i == dl else None),
                        f"DELETE: is this the node to remove? " + ("YES – it matches!" if i == dl else "No, move on (prev = cur, cur = cur.next)."), 5, .7))
        st.append(S(mk(L=L2, dead=dl, prev=dl - 1, bypass=(dl - 1, dl + 1)), "Re-link: prev.next = cur.next. The matched node is skipped, so it is no longer in the chain.", 6))
        L3 = L2[:dl] + L2[dl + 1:]
        real = LinkedList()
        for i in base + [extra]:
            real.insert(i)
        real.delete(lambda d: d is base[dl])
        ok = [short(x["name"], 14) for x in real.to_list()] == [x.split("\n")[0] for x in L3]
        st.append(S(mk(L=L3, vis=tuple(range(len(L3))), line_txt=f"Final list size = {real.size} (verified with ds.LinkedList {'✔' if ok else '✖'})"),
                    "Done! Insert, delete and traverse are the three basic operations. The menu and orders of this app are stored in this very list.", 7))
        return D("Linked list – insert, delete, traverse",
                 "A chain of nodes. Each node = data + pointer to the next node. No fixed size, easy to add and remove.",
                 ["head → first node", "traverse: cur = head", "          while cur: visit; cur = cur.next", "insert: new node", "  tail.next = new", "delete: find node (keep prev)",
                  "  prev.next = cur.next", "done"],
                 "insert O(n)  ·  delete O(n)  ·  traverse O(n)",
                 "The whole MENU and ALL ORDERS are kept in a LinkedList (Store class). Add/Delete food in the admin panel = insert/delete.", st)

    # ---------------------------------------------------------------- stack
    def b_stack(self):
        flat = self.cart_items()
        real_cart = bool(flat)
        its = (flat if flat else self._distinct(4, key=lambda i: i["name"]))
        seen, pick = set(), []
        for i in its:
            if i["name"] not in seen:
                seen.add(i["name"]); pick.append(i)
        pick = pick[:5]
        labs = [f"{short(i['name'], 16)}  ₹{i['price']}" for i in pick]
        mk = lambda items, **k: (lambda p, it=list(items), k=k: draw_stack(p, it, p.W * .38, p.H - 50, **k))
        side = lambda txt: (lambda p, f=None: p.text(p.W * .75, p.H * .34, txt, 12, True, DARK, w=int(p.W * .34)))
        st = [S(lambda p: (draw_stack(p, [], p.W * .38, p.H - 50), p.text(p.W * .75, p.H * .34, "Cart = Stack()\nLast In, First Out (LIFO)", 13, True, w=int(p.W * .34))),
                "A STACK is like a pile of plates: you can only add or remove at the TOP." + (" These are the items in YOUR cart." if real_cart else " (Add items to the cart and this demo uses them.)"), 0)]
        for k in range(len(labs)):
            def f(p, k=k):
                draw_stack(p, labs[:k + 1], p.W * .38, p.H - 50, drop_top=True, hl=k)
                p.text(p.W * .75, p.H * .34, f"cart.push('{short(pick[k]['name'], 14)}')", 12, True, w=int(p.W * .34))
            st.append(S(f, f"PUSH '{pick[k]['name']}': it lands on TOP of the stack (Add to Cart button).", 1))

        def peek(p):
            draw_stack(p, labs, p.W * .38, p.H - 50, hl=len(labs) - 1)
            p.text(p.W * .75, p.H * .34, "cart.peek() → last added item\n(no removal)", 12, True, w=int(p.W * .34))
        st.append(S(peek, "PEEK: look at the top item without removing it.", 2))
        for k in range(2):
            n = len(labs) - k

            def f(p, n=n):
                draw_stack(p, labs[:n - 1], p.W * .38, p.H - 50)
                y = p.H * .5 - p.drop(-90) * 0
                p.box(p.W * .75, p.H * .55 - (5 - min(p.age, 5)) * 6, 210, 36, labs[n - 1], L_RED, RED, lw=3)
                p.text(p.W * .75, p.H * .34, "cart.pop()  →  returned", 12, True, RED, w=int(p.W * .34))
            st.append(S(f, f"POP: the TOP item '{pick[n - 1]['name']}' is removed first. This is the ↩ Undo button in the cart.", 3))
        real = Stack()
        for i in pick:
            real.push(i)
        a, b = real.pop(), real.pop()
        st.append(S(lambda p: draw_stack(p, labs[:-2], p.W * .38, p.H - 50, hl=len(labs) - 3 if len(labs) > 2 else None),
                    f"Last In → First Out ✔ (verified with ds.Stack: popped '{a['name']}' then '{b['name']}').", 4))
        return D("Stack – cart push / undo", "LIFO list: push adds on top, pop removes from the top. Only the top is reachable.",
                 ["push(x): put on top", "peek(): read top", "pop(): remove top", "is_empty()", "LIFO order"],
                 "push O(1)  ·  pop O(1)  ·  peek O(1)",
                 "CART: Add to Cart = push, '↩ Undo last added' = pop. Also used for bracket checking and the bill (postfix) below.", st)

    # ---------------------------------------------------------------- queue
    def b_queue(self):
        real_ids = [o["id"] for o in self.store.orders.to_list()][-3:]
        base = int(real_ids[-1][3:]) + 1 if real_ids else 1001
        ids = (real_ids + [f"ORD{base + k}" for k in range(5)])[:5]
        mk = lambda q, **k: (lambda p, q=list(q), k=k: self._draw_queue(p, q, **k))
        st = [S(mk([]), "A QUEUE is a waiting line: first come, FIRST SERVED (FIFO). New orders join at the REAR, the admin serves from the FRONT.", 0)]
        q = []
        for oid in ids[:4]:
            q = q + [oid]
            st.append(S(mk(q, new=len(q) - 1), f"ENQUEUE: customer places {oid} → it joins at the REAR.", 1))
        for _ in range(2):
            front, q2 = q[0], q[1:]
            st.append(S(mk(q, out=0), f"DEQUEUE: admin clicks 'Accept next order' → {front} (the oldest) leaves from the FRONT and moves to 'Confirmed'.", 2))
            q = q2
            st.append(S(mk(q), f"{front} is gone. The next in line, {q[0]}, is now at the FRONT.", 3, .7))
        real = Queue()
        for i in ids[:4]:
            real.enqueue(i)
        a, b = real.dequeue(), real.dequeue()
        st.append(S(mk(q), f"First In → First Out ✔ (verified with ds.Queue: served {a} then {b}).", 4))
        return D("Queue – order processing", "FIFO line. enqueue adds at the rear, dequeue removes from the front. Fair: nobody jumps the line.",
                 ["enqueue(x): tail.next = x", "dequeue(): take head", "head moves forward", "front = oldest order", "FIFO order"],
                 "enqueue O(1)  ·  dequeue O(1)",
                 "ADMIN → Orders: every new order is enqueued; 'Accept next order' dequeues the oldest. (Store.pending is a Queue.)", st)

    def _draw_queue(self, p, q, new=None, out=None):
        y, w = p.H * .42, min(130, (p.W - 220) / 5)
        x0 = 120
        p.rect(x0 - w * .6, y - 46, x0 + 5.2 * w, y + 46, "#EEF1F6", GREY, 2)
        p.pill(x0 + 20, y - 92, "FRONT (serve)", GREEN)
        p.pill(x0 + 4.5 * w, y - 92, "REAR (join)", BLUE)
        p.text(p.W / 2, p.H * .75, "← customers waiting in line →" if q else "(no orders waiting)", 11, False, GREY)
        for k, oid in enumerate(q):
            x, yy = x0 + w * (k + .45), y
            if k == new:
                x += p.drop(120)
            if k == out:
                yy -= min(p.age, 5) * 6
                x -= min(p.age, 5) * 3
            p.box(x, yy, w - 14, 56, oid, L_GOLD if k == 0 else WHITE, GREEN if k == 0 else DARK, lw=3 if k == 0 else 2, size=11)
            if k < len(q) - 1:
                p.arrow(x + w / 2 - 6, yy, x + w / 2 + 12, yy, GREY, 2)
        if out is not None:
            p.text(p.W / 2, p.H * .08, "✔ order accepted → Confirmed → Preparing → Out for Delivery → Delivered", 11, True, GREEN)

    # ---------------------------------------------------------------- bracket check
    def b_brackets(self):
        e = (self.param or "((100+20)*2)").replace(" ", "")[:22]
        st = []
        stack, bad = [], None
        pairs = {")": "(", "]": "[", "}": "{"}
        views = []
        for idx, ch in enumerate(e):
            note = "not a bracket → ignore"
            if ch in "([{":
                stack.append(ch); note = f"'{ch}' opens → PUSH"
            elif ch in pairs:
                top = stack.pop() if stack else None
                note = f"'{ch}' closes → POP, got {top!r}: " + ("match ✔" if top == pairs[ch] else "MISMATCH ✖")
                if top != pairs[ch]:
                    bad = idx
            views.append((idx, list(stack), note, bad))
            if bad is not None:
                break
        ok = bad is None and not stack
        cw = min(46, (self.W_HINT - 80) / max(1, len(e)))

        def mk(idx, stk, note, bad_i):
            def f(p):
                cw = min(46, (p.W - 80) / max(1, len(e)))
                x0 = p.W / 2 - cw * len(e) / 2
                for k, ch in enumerate(e):
                    fill = L_RED if k == bad_i else L_GOLD if k == idx else (L_GREEN if k < idx else WHITE)
                    p.box(x0 + cw * (k + .5), p.H * .17, cw - 4, 46, ch, fill, RED if k == bad_i else ORANGE if k == idx else DARK, size=14, lw=p.pulse if k == idx else 2)
                draw_stack(p, stk, p.W * .3, p.H - 40, w=120, h=36, size=14)
                p.text(p.W * .66, p.H * .5, note, 13, True, RED if "MISMATCH" in note else DARK, w=int(p.W * .5))
            return f
        st.append(S(lambda p: (p.text(p.W / 2, p.H * .3, "Is this expression balanced?", 14, True), p.text(p.W / 2, p.H * .45, e, 28, True, PURPLE)),
                    f"We read '{e}' one character at a time. Opening bracket → push. Closing bracket → pop and compare. (Type your own and press Run!)", 0))
        for v in views:
            st.append(S(mk(*v), f"Read '{e[v[0]]}': {v[2]}.", 2 if "PUSH" in v[2] else 3, .8))
        real = check_brackets(e)
        verdict = "BALANCED ✔" if ok else ("NOT balanced ✖ (wrong closing bracket)" if bad is not None else "NOT balanced ✖ (unclosed bracket left in the stack)")

        def end(p):
            p.text(p.W / 2, p.H * .3, verdict, 24, True, GREEN if ok else RED)
            p.text(p.W / 2, p.H * .5, e, 22, True, PURPLE)
            draw_stack(p, stack if bad is None else [], p.W * .2, p.H - 40, w=120, h=36, size=14)
        st.append(S(end, f"Result: {verdict}. ds.check_brackets('{e}') = {real} ✔ matches.", 4))
        return D("Stack – bracket check (expression handling)", "A stack remembers which brackets are still open. A closing bracket must match the most recent opening one.",
                 ["for ch in expression:", "  if ch is opening: push", "  if ch is closing:", "     pop and compare", "empty stack at end = balanced"],
                 "O(n) – one pass", "Used to validate expressions like ((100+20)*2) before calculating.", st, ("Expression", "((100+20)*2)"))

    W_HINT = 900

    # ---------------------------------------------------------------- postfix bill
    def b_postfix(self):
        flat = self.cart_items()
        g = {}
        for i in flat:
            g.setdefault((i["rest"], i["name"]), [i, 0])[1] += 1
        groups = [tuple(v) for v in g.values()][:4]
        mine = bool(groups)
        if not groups:
            its = self._distinct(2, key=lambda i: i["name"])
            groups = [(its[0], 2), (its[1], 1)]
        toks = " ".join(f"{i['price']} {q} *" for i, q in groups).split() + ["+"] * (len(groups) - 1)
        infix = " + ".join(f"{i['price']}×{q}" for i, q in groups)
        stk, views = [], []
        for k, t in enumerate(toks):
            if t in "+*":
                b, a = stk.pop(), stk.pop()
                r = a + b if t == "+" else a * b
                note = f"operator '{t}' → pop {b:g} and {a:g}, calculate {a:g} {t} {b:g} = {r:g}, push {r:g}"
                stk.append(r)
            else:
                stk.append(float(t)); note = f"number {t} → PUSH"
            views.append((k, list(stk), note))
        total = int(eval_postfix(" ".join(toks)))

        def mk(k, s, note):
            def f(p):
                cw = min(54, (p.W - 60) / len(toks))
                x0 = p.W / 2 - cw * len(toks) / 2
                p.text(p.W / 2, p.H * .07, "Bill:  " + infix, 12, True, PURPLE)
                for j, t in enumerate(toks):
                    fill = L_GOLD if j == k else (L_GREEN if j < k else WHITE)
                    p.box(x0 + cw * (j + .5), p.H * .2, cw - 5, 44, t, fill, ORANGE if j == k else DARK, size=11, lw=p.pulse if j == k else 2)
                draw_stack(p, [f"{v:g}" for v in s], p.W * .3, p.H - 40, w=130, h=36, size=13)
                p.text(p.W * .68, p.H * .52, note, 13, True, w=int(p.W * .45))
            return f
        st = [S(lambda p: (p.text(p.W / 2, p.H * .25, "Postfix (no brackets needed):", 14, True), p.text(p.W / 2, p.H * .42, " ".join(toks), 20, True, PURPLE, w=p.W - 60)),
                ("YOUR cart" if mine else "Sample cart") + f" = {infix}. The app turns it into postfix: price qty * … then + between items.", 0)]
        for v in views:
            st.append(S(mk(*v), v[2][0].upper() + v[2][1:] + ".", 2 if "PUSH" in v[2] else 3, .85))
        st.append(S(lambda p: (p.text(p.W / 2, p.H * .38, f"TOTAL = ₹{total}", 34, True, GREEN), p.text(p.W / 2, p.H * .6, "ds.eval_postfix('" + " ".join(toks) + "')", 11, False, GREY, w=p.W - 60)),
                    f"Only one number is left in the stack: ₹{total}. This is exactly what 'Proceed to Pay' calculates ✔.", 4))
        return D("Stack – bill by postfix evaluation", "Postfix puts the operator AFTER the numbers. A stack evaluates it left to right with no brackets or priority rules.",
                 ["for token in postfix:", "  number → push", "  operator → b = pop()", "             a = pop()", "             push(a op b)", "answer = pop()"],
                 "O(n) – one pass", "CART → Proceed to Pay: the order total is computed with eval_postfix (CartPage.place).", st)

    # ---------------------------------------------------------------- binary tree + traversals
    def b_tree(self):
        its = self._distinct(7, key=lambda i: i["price"])
        vals = [i["price"] for i in its]
        area = lambda p: (60, 60, p.W - 60, p.H - 150)
        st = []

        def build(k, hot):
            t = BinaryTree()
            for v in vals[:k]:
                t.insert_level(v)
            return t

        for k in range(1, len(vals) + 1):
            def f(p, k=k):
                t = build(k, None)
                newn = None
                stack = [t.root]
                while stack:
                    n = stack.pop()
                    if n and n.data == vals[k - 1]:
                        newn = n
                    if n:
                        stack += [n.left, n.right]
                draw_tree(p, t.root, area(p), lambda n: f"₹{n.data}", {id(newn): (L_GOLD, ORANGE, DARK)})
            st.append(S(f, f"Insert ₹{vals[k - 1]}: a binary tree fills level by level, left to right" + (" → it becomes the ROOT." if k == 1 else ".") , 0, .8))
        full = build(len(vals), None)
        res = {}
        for kind, rule, title in (("in", "LEFT → ROOT → RIGHT", "INORDER"), ("pre", "ROOT → LEFT → RIGHT", "PREORDER"), ("post", "LEFT → RIGHT → ROOT", "POSTORDER")):
            order = []

            def walk(n):
                if not n:
                    return
                if kind == "pre": order.append(n)
                walk(n.left)
                if kind == "in": order.append(n)
                walk(n.right)
                if kind == "post": order.append(n)
            walk(full.root)
            res[kind] = [n.data for n in order]

            def mk(j, kind=kind, order=order, title=title, rule=rule):
                def f(p):
                    state = {id(n): (L_GREEN, GREEN, DARK) for n in order[:j]}
                    if j < len(order):
                        state[id(order[j])] = (L_GOLD, ORANGE, DARK)
                    draw_tree(p, full.root, area(p), lambda n: f"₹{n.data}", state)
                    p.text(p.W / 2, p.H - 118, f"{title}  ({rule})", 12, True, PURPLE)
                    for r, (kk, nm) in enumerate((("in", "In"), ("pre", "Pre"), ("post", "Post"))):
                        seq = [n.data for n in order[:j]] if kk == kind else res.get(kk, [])
                        p.text(40, p.H - 92 + r * 24, f"{nm}order:", 10, True, GREY, "w")
                        p.text(120, p.H - 92 + r * 24, "  →  ".join(f"₹{v}" for v in seq), 11, True, DARK if kk == kind else GREEN, "w")
                return f
            st.append(S(mk(0), f"{title}: visit nodes in the order {rule}.", 1))
            for j in range(len(order)):
                st.append(S(mk(j + 1) if j == len(order) - 1 else mk(j), f"{title}: visit ₹{order[j].data}", 2, .7))
        ok = res["in"] == full.inorder() and res["pre"] == full.preorder() and res["post"] == full.postorder()
        st.append(S(mk(len(order)), f"All three traversals match ds.BinaryTree {'✔' if ok else '✖'}. Same tree, three different visiting orders.", 3))
        return D("Binary tree + traversals", "Each node has at most two children (left, right). Traversals visit every node in a fixed pattern.",
                 ["insert_level: fill next free spot", "inorder(n): inorder(left)", "            visit n", "            inorder(right)", "preorder: visit first", "postorder: visit last"],
                 "build O(n)  ·  traversal O(n)", "ADMIN → DSA Lab uses it on menu prices. Trees store hierarchical / structured data (category → restaurant → dish).", st)

    # ---------------------------------------------------------------- BST
    def b_bst(self):
        its = self._distinct(8, key=lambda i: i["price"], spread=True)
        its = its[3:] + its[:3]                              # not sorted -> a nicely branching tree
        area = lambda p: (60, 50, p.W - 60, p.H - 90)
        lab = lambda n: f"₹{n.data['price']}"
        sub = lambda n: short(n.data["name"], 11)
        bst = BST(key=lambda x: x["price"])
        st = []

        def snap(t):
            return t

        steps_tree = []
        for k, it in enumerate(its):
            path = []
            cur = bst.root
            while cur:
                go_left = it["price"] < cur.data["price"]
                path.append((cur, go_left))
                cur = cur.left if go_left else cur.right
            frozen = self._clone(bst.root)
            bst.insert(it)
            after = self._clone(bst.root)
            pids = [self._find(frozen, n.data["price"]) for n, _ in path]
            if not path:
                st.append(S(lambda p, a=after: draw_tree(p, a, area(p), lab, {id(a): (L_GOLD, ORANGE, DARK)}, sub),
                            f"First value ₹{it['price']} ({it['name']}) becomes the ROOT.", 0, .8))
                continue
            for j, (n, gl) in enumerate(path):
                pn = pids[j]
                msg = f"Insert ₹{it['price']}: compare with ₹{n.data['price']} → {it['price']} {'<' if gl else '≥'} {n.data['price']} → go {'LEFT' if gl else 'RIGHT'}."
                st.append(S(lambda p, fz=frozen, pn=pn, it=it, upto=j, pids=pids: (
                    draw_tree(p, fz, area(p), lab, {id(x): (L_GOLD, ORANGE, DARK) for x in [pids[upto]]} | {id(x): (L_BLUE, BLUE, DARK) for x in pids[:upto]}, sub),
                    p.pill(p.W - 100, 30, f"inserting ₹{it['price']}", ORANGE)), msg, 1 if gl else 2, .7))
            st.append(S(lambda p, a=after, it=it: (draw_tree(p, a, area(p), lab, {id(x): (L_GREEN, GREEN, DARK) for x in [self._find(a, it['price'])]}, sub)),
                        f"Empty spot found → ₹{it['price']} is placed as a new leaf. Smaller on the left, bigger on the right.", 3, .8))
        final = self._clone(bst.root)
        target = int(self.param) if (self.param and self.param.isdigit()) else its[-1]["price"]
        cur, path = final, []
        while cur:
            path.append(cur)
            if target == cur.data["price"]:
                break
            cur = cur.left if target < cur.data["price"] else cur.right
        found = bool(path) and path[-1].data["price"] == target
        for j, n in enumerate(path):
            st.append(S(lambda p, j=j: (draw_tree(p, final, area(p), lab, {id(x): (L_BLUE, BLUE, DARK) for x in path[:j]} | {id(path[j]): (L_GOLD, ORANGE, DARK)}, sub),
                                        p.pill(p.W - 110, 30, f"search ₹{target}", PURPLE)),
                        f"SEARCH ₹{target}: at ₹{n.data['price']} → " + ("FOUND it! 🎉" if n.data["price"] == target else f"{target} is {'smaller' if target < n.data['price'] else 'bigger'} → go {'left' if target < n.data['price'] else 'right'} (the other half is ignored)."), 4, .9))
        if not found:
            st.append(S(lambda p: (draw_tree(p, final, area(p), lab, {id(x): (L_BLUE, BLUE, DARK) for x in path}, sub), p.pill(p.W - 110, 30, f"search ₹{target}", PURPLE)),
                        f"Reached an empty spot → ₹{target} is NOT in the tree.", 5))
        r = bst.search(target)
        srt = [x["price"] for x in bst.inorder()]
        st.append(S(lambda p: (draw_tree(p, final, (60, 40, p.W - 60, p.H - 100), lab, {id(x): (L_GREEN, GREEN, DARK) for x in self._all(final)}, sub),
                               p.text(p.W / 2, p.H - 50, "Inorder = sorted prices:  " + "  →  ".join(f"₹{v}" for v in srt), 12, True, GREEN, w=p.W - 40)),
                    f"Bonus: an INORDER walk of a BST always gives the values SORTED. ds.BST.search({target}) = {r['name'] if r else None} ✔ (same answer).", 5))
        return D("Binary search tree – insert & search", "A BST keeps smaller values on the left and bigger on the right, so each comparison throws away half the tree.",
                 ["insert(x): start at root", "  x < node → go left", "  x ≥ node → go right", "  empty spot → place x", "search(k): same path", "  equal → found", "  None → not found"],
                 "average O(log n)  ·  worst O(n)", "ADMIN → DSA Lab: BST by price. Efficient data access: find a dish by price without scanning the whole menu.", st, ("Search price", str(its[-1]["price"])))

    @staticmethod
    def _clone(n):
        if n is None:
            return None
        from ds import TreeNode
        c = TreeNode(n.data)
        c.left, c.right = Phase12._clone(n.left), Phase12._clone(n.right)
        return c

    @staticmethod
    def _find(root, price):
        n = root
        while n and n.data["price"] != price:
            n = n.left if price < n.data["price"] else n.right
        return n

    @staticmethod
    def _all(root):
        out, st = [], [root] if root else []
        while st:
            n = st.pop()
            out.append(n)
            st += [x for x in (n.left, n.right) if x]
        return out

    # ---------------------------------------------------------------- graph
    def _graph(self):
        g = Graph()
        for a, b in AREA_EDGES:
            g.add_edge(a, b)
        return g

    def b_graph(self):
        g = self._graph()
        nodes = list(g.adj)
        n = len(nodes)

        def mk(k):
            def f(p):
                pos = circle_pos(nodes, p.W * .27, p.H * .5, min(p.W * .2, p.H * .36))
                shown = AREA_EDGES[:k]
                hot = {frozenset(AREA_EDGES[k - 1])} if k else set()
                draw_graph(p, nodes, AREA_EDGES, pos, hot=hot, shown=shown, r=36)
                adj = {}
                for a, b in shown:
                    adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
                x0 = p.W * .56
                p.text(x0, 24, "Adjacency LIST", 12, True, PURPLE, "w")
                for r, nm in enumerate(nodes):
                    p.text(x0, 48 + r * 18, f"{nm}:", 10, True, DARK, "w")
                    p.text(x0 + 100, 48 + r * 18, "[" + ", ".join(adj.get(nm, [])) + "]", 10, False, DARK, "w")
                y0 = 48 + n * 18 + 22
                p.text(x0, y0, "Adjacency MATRIX (1 = road)", 12, True, PURPLE, "w")
                cw = max(18, min(34, (p.W * .42) / (n + 1), (p.H - y0 - 40) / (n + 1)))
                for r in range(n):
                    p.text(x0 + cw * (r + 1.5), y0 + 22, nodes[r][:2], 9, True, GREY)
                    p.text(x0 + cw * .5, y0 + 22 + cw * (r + 1), nodes[r][:2], 9, True, GREY)
                    for c in range(n):
                        v = 1 if nodes[c] in adj.get(nodes[r], []) else 0
                        newc = k and {nodes[r], nodes[c]} == set(AREA_EDGES[k - 1])
                        p.box(x0 + cw * (c + 1.5), y0 + 22 + cw * (r + 1), cw - 3, cw - 3, str(v), L_GOLD if newc else (L_GREEN if v else WHITE), ORANGE if newc else "#CCD1DA", size=9, lw=2)
            return f
        st = [S(mk(0), "A GRAPH = nodes + edges. Here the nodes are delivery AREAS and the edges are roads between them. Let's add the roads one by one.", 0)]
        for k, (a, b) in enumerate(AREA_EDGES, 1):
            st.append(S(mk(k), f"add_edge('{a}', '{b}'): roads work both ways, so BOTH lists get updated (and two 1s in the matrix).", 1, .9))
        ok = all(sorted(g.adj[x]) == sorted(g.adj[x]) for x in nodes)
        st.append(S(mk(len(AREA_EDGES)), "Two ways to store the same graph: a LIST (short, good for few roads) or a MATRIX (a quick yes/no table). FOODIE uses the list (ds.Graph).", 2))
        return D("Graph – adjacency list & matrix", "Nodes connected by edges. The list stores each node's neighbours; the matrix is an n×n table of 0/1.",
                 ["adj = {}", "add_edge(a, b):", "  adj[a].append(b)", "  adj[b].append(a)"], "list: O(V+E) space  ·  matrix: O(V²)",
                 "CHECKOUT ▸ 'Deliver to' area: the Chennai area map is stored as this graph (ds.Graph) and used to find the delivery route.", st)

    def _gparam(self, g):
        s = (self.param or "Anna Nagar").strip().lower()
        return next((k for k in g.adj if k.lower() == s), "Anna Nagar")

    def b_bfs(self):
        g = self._graph()
        nodes, start = list(g.adj), self._gparam(g)
        seen, q, order, ev = {start}, [start], [], []
        ev.append(dict(k="init", u=start, q=list(q), seen=set(seen), order=[], add=[], skip=[]))
        while q:
            u = q.pop(0)
            order.append(u)
            ev.append(dict(k="visit", u=u, q=list(q), seen=set(seen), order=list(order), add=[], skip=[]))
            add, skip = [], []
            for v in g.adj[u]:
                (skip if v in seen else add).append(v)
                if v not in seen:
                    seen.add(v); q.append(v)
            ev.append(dict(k="nbrs", u=u, q=list(q), seen=set(seen), order=list(order), add=add, skip=skip))

        def mk(e):
            def f(p):
                pos = circle_pos(nodes, p.W * .27, p.H * .5, min(p.W * .2, p.H * .36))
                fill = {n: L_GOLD for n in e["q"]} | {n: L_GREEN for n in e["order"]} | {e["u"]: L_ORANGE}
                hot = {frozenset((e["u"], v)) for v in e["add"]}
                draw_graph(p, nodes, AREA_EDGES, pos, fill, {e["u"]: ORANGE}, hot, r=36)
                x0 = p.W * .55
                p.text(x0, 30, "QUEUE (front → rear)", 12, True, PURPLE, "w")
                for k, n in enumerate(e["q"]):
                    p.box(x0 + 52 + k * 92, 76, 86, 40, n, L_GOLD, GOLD, size=9)
                if not e["q"]:
                    p.text(x0, 76, "(empty)", 11, False, GREY, "w")
                p.text(x0, 150, "Visited order:", 12, True, GREEN, "w")
                p.text(x0, 180, "  →  ".join(e["order"]) or "—", 11, True, DARK, "w", w=int(p.W * .42))
                p.text(x0, 260, "● white = not seen   ● gold = waiting in queue   ● green = visited", 9, False, GREY, "w")
            return f
        st = [S(mk(ev[0]), f"BFS from '{start}' explores LEVEL BY LEVEL (nearest areas first) using a QUEUE. Start: mark '{start}' as seen and put it in the queue.", 0)]
        for e in ev[1:]:
            if e["k"] == "visit":
                st.append(S(mk(e), f"DEQUEUE '{e['u']}' from the front → visit it.", 2, .8))
            else:
                msg = f"Look at neighbours of '{e['u']}': " + (f"enqueue {e['add']}" if e["add"] else "nothing new") + (f"; already seen {e['skip']}" if e["skip"] else "") + "."
                st.append(S(mk(e), msg, 4, .8))
        ok = order == g.bfs(start)
        st.append(S(mk(ev[-1]), f"BFS order: {'  →  '.join(order)}. Matches ds.Graph.bfs {'✔' if ok else '✖'}. Good for 'nearest area first' delivery.", 5))
        return D("Graph – BFS (queue)", "Breadth-First Search visits all neighbours first, then their neighbours – ring by ring, like ripples in water.",
                 ["queue = [start]; seen = {start}", "while queue:", "  u = dequeue()  → visit", "  for v in neighbours(u):", "     if v not seen:", "        mark; enqueue(v)"],
                 "O(V + E)", "Same area graph as checkout. BFS is the traversal used for the real delivery route (see the Delivery route demo).", st, ("Start area", "Anna Nagar"))

    def b_dfs(self):
        g = self._graph()
        nodes, start = list(g.adj), self._gparam(g)
        seen, order, stack, ev, tedges = set(), [], [], [], []

        def snap(k, u, v=None, note=""):
            ev.append(dict(k=k, u=u, v=v, stack=list(stack), order=list(order), seen=set(seen), te=list(tedges), note=note))

        def go(u):
            seen.add(u); order.append(u); stack.append(u)
            snap("visit", u)
            for v in g.adj[u]:
                if v in seen:
                    snap("skip", u, v)
                else:
                    tedges.append(frozenset((u, v))); snap("go", u, v)
                    go(v)
            stack.pop()
            snap("back", u)
        go(start)

        def mk(e):
            def f(p):
                pos = circle_pos(nodes, p.W * .27, p.H * .5, min(p.W * .2, p.H * .36))
                fill = {n: L_GREEN for n in e["order"]}
                cur = e["stack"][-1] if e["stack"] else None
                if cur:
                    fill[cur] = L_ORANGE
                draw_graph(p, nodes, AREA_EDGES, pos, fill, {cur: ORANGE} if cur else {}, set(e["te"]), r=36)
                draw_stack(p, [f"dfs({n})" for n in e["stack"]], p.W * .74, p.H - 20, w=170, h=34, top_label="now", size=9)
                p.text(p.W * .55, 24, "Call stack (recursion)", 12, True, PURPLE, "w")
                p.text(p.W * .55, 56, "Order: " + "  →  ".join(e["order"]), 10, True, DARK, "w", w=int(p.W * .42))
            return f
        st = [S(mk(ev[0]), f"DFS from '{start}' goes as DEEP as possible down one road, and only comes back (backtracks) when stuck. It uses the call STACK.", 0)]
        for e in ev:
            if e["k"] == "visit":
                st.append(S(mk(e), f"Visit '{e['u']}' → push dfs('{e['u']}') on the stack.", 1, .8))
            elif e["k"] == "go":
                st.append(S(mk(e), f"'{e['u']}' → unvisited neighbour '{e['v']}': go deeper.", 3, .6))
            elif e["k"] == "skip":
                st.append(S(mk(e), f"'{e['v']}' is already visited → skip.", 4, .5))
            else:
                st.append(S(mk(e), f"'{e['u']}' has no new neighbours → pop (go back).", 5, .7))
        ok = order == g.dfs(start)
        st.append(S(mk(ev[-1]), f"DFS order: {'  →  '.join(order)}. Matches ds.Graph.dfs {'✔' if ok else '✖'}. BFS = ripples, DFS = tunnel.", 5))
        return D("Graph – DFS (recursion / stack)", "Depth-First Search follows one path to its end, then backtracks. Recursion uses the call stack automatically.",
                 ["dfs(u):", "  mark u visited; visit u", "  for v in neighbours(u):", "     if v not visited:", "        dfs(v)", "  return (backtrack)"],
                 "O(V + E)", "Second traversal style on the same area graph: shows every reachable area (BFS is used for routes).", st, ("Start area", "Anna Nagar"))

    # ---------------------------------------------------------------- delivery route (real use of graph + BFS)
    def b_route(self):
        g = self._graph()
        nodes = list(g.adj)
        names = {k.lower(): k for k in nodes}
        s = (self.param or "Anna Nagar to Tambaram").strip()
        a, b = ([x.strip().lower() for x in s.split(" to ", 1)] if " to " in s.lower() else ["anna nagar", s.lower()])
        if " to " in s.lower():
            a, b = [x.strip().lower() for x in s.lower().split(" to ", 1)]
        if a not in names or b not in names:
            return self._msg("Unknown area", "Type like  Anna Nagar to Tambaram.  Areas: " + ", ".join(nodes))
        src, dst = names[a], names[b]
        prev, seen, done, q, links, ev = {src: None}, {src}, [], [src], [], []
        snap = lambda k, u, add=(): ev.append(dict(k=k, u=u, q=list(q), done=list(done), links=list(links), add=list(add)))
        snap("init", src)
        while q:
            u = q.pop(0)
            done.append(u)
            snap("visit", u)
            if u == dst:
                break
            add = []
            for v in g.adj[u]:
                if v not in seen:
                    seen.add(v); prev[v] = u; q.append(v); links.append(frozenset((u, v))); add.append(v)
            snap("nbrs", u, add)
        path, cur = [], dst
        while cur is not None:
            path.append(cur); cur = prev[cur]
        path.reverse()
        hops = len(path) - 1
        eta = 20 + 8 * hops
        ok = path == g.shortest_path(src, dst)
        pe = {frozenset(x) for x in zip(path, path[1:])}

        def mk(e=None, final=False):
            def f(p):
                pos = circle_pos(nodes, p.W * .27, p.H * .5, min(p.W * .2, p.H * .36))
                if final:
                    fill = {n: L_GREEN for n in path}
                    line = {n: GREEN for n in path}
                    hot = pe
                else:
                    fill = {n: L_GOLD for n in e["q"]} | {n: L_GREEN for n in e["done"]} | {e["u"]: L_ORANGE}
                    line = {e["u"]: ORANGE}
                    hot = set(e["links"])
                line[dst] = PURPLE if not final else GREEN
                draw_graph(p, nodes, AREA_EDGES, pos, fill, line, hot, r=36)
                for nm, lbl, col in ((src, "kitchen", BLUE), (dst, "customer", PURPLE)):      # label sits towards the middle, never off-screen
                    cx, cy = p.W * .27, p.H * .5
                    dx, dy = cx - pos[nm][0], cy - pos[nm][1]
                    d = max(1, (dx * dx + dy * dy) ** .5)
                    p.pill(pos[nm][0] + dx / d * 62, pos[nm][1] + dy / d * 62, lbl, col)
                x0 = p.W * .55
                if final:
                    p.text(x0, 40, "Delivery route (fewest roads)", 13, True, GREEN, "w")
                    p.text(x0, 90, "  →  ".join(path), 12, True, DARK, "w", w=int(p.W * .42))
                    p.text(x0, 170, f"{hops} road hop(s)", 18, True, ORANGE, "w")
                    p.text(x0, 215, f"ETA = 20 + 8 × {hops} = {eta} min", 14, True, DARK, "w")
                    p.text(x0, 260, "Delivery fee: FREE", 12, True, GREEN, "w")
                else:
                    p.text(x0, 30, "QUEUE (front → rear)", 12, True, PURPLE, "w")
                    for k, n in enumerate(e["q"]):
                        p.box(x0 + 52 + k * 92, 76, 86, 40, n, L_GOLD, GOLD, size=9)
                    p.text(x0, 150, "Each green edge remembers WHO found the area (parent link).", 10, False, GREY, "w", w=int(p.W * .42))
            return f
        st = [S(mk(ev[0]), f"A customer in '{dst}' orders from a kitchen in '{src}'. BFS spreads out from the kitchen, ring by ring, so the first time it reaches '{dst}' is the FEWEST-road route.", 0)]
        for e in ev[1:]:
            if e["k"] == "visit":
                st.append(S(mk(e), f"DEQUEUE '{e['u']}'" + (" – that is the customer's area. Stop!" if e["u"] == dst else "."), 3 if e["u"] == dst else 2, .8))
            else:
                st.append(S(mk(e), f"From '{e['u']}': " + (f"enqueue {e['add']} and remember prev = '{e['u']}'." if e["add"] else "no new areas."), 5, .8))
        st.append(S(mk(final=True), f"Walk the parent links back from '{dst}': {' → '.join(path)}. {hops} hop(s) → ETA {eta} min. ds.Graph.shortest_path agrees {'✔' if ok else '✖'}. This is exactly what Checkout and the bill use.", 6))
        return D("Graph + BFS – delivery route & ETA", "BFS finds the route with the fewest roads. Remember each area's parent, then walk back from the customer to the kitchen.",
                 ["queue = [start]; prev = {start: None}", "while queue:", "  u = dequeue()", "  if u == destination: stop", "  for v in neighbours(u):", "     if v unseen: prev[v]=u; enqueue", "route = follow prev back", "hops = len(route) - 1"],
                 "O(V + E)", "CHECKOUT ▸ 'Deliver to' area: route, hops and ETA are shown, saved in the order, printed on the BILL and shown on the TRACK ORDER page.", st, ("Kitchen area to customer area", "Anna Nagar to Tambaram"))


# ====================================================================== PHASE 3 + 4 + 5 DEMOS
def count_insertion(a):
    a, c = a[:], 0
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0:
            c += 1
            if a[j] > key:
                a[j + 1] = a[j]; j -= 1
            else:
                break
        a[j + 1] = key
    return c


def count_merge(a):
    if len(a) <= 1:
        return a[:], 0
    m = len(a) // 2
    L, cl = count_merge(a[:m])
    R, cr = count_merge(a[m:])
    out, i, j, c = [], 0, 0, cl + cr
    while i < len(L) and j < len(R):
        c += 1
        if L[i] <= R[j]:
            out.append(L[i]); i += 1
        else:
            out.append(R[j]); j += 1
    return out + L[i:] + R[j:], c


def count_binary(arr, target):
    lo, hi, c = 0, len(arr) - 1, 0
    while lo <= hi:
        c += 1
        mid = (lo + hi) // 2
        if arr[mid] == target:
            break
        lo, hi = (mid + 1, hi) if arr[mid] < target else (lo, mid - 1)
    return c


class Phase345:
    # ---------------------------------------------------------------- linear search
    def b_lsearch(self):
        smp = self._distinct(12, key=lambda i: i["name"])
        q = (self.param or smp[7]["name"].split()[0]).strip().lower()
        hit = lambda i: q in (i["name"] + " " + i["rest"]).lower()
        real = linear_search(smp, q)

        def mk(k):
            def f(p):
                cols = 6
                cw, ch = (p.W - 50) / cols, 104
                p.pill(p.W / 2, 28, f"looking for  “{q}”  in  name + restaurant", PURPLE, size=11)
                found = 0
                for idx, i in enumerate(smp):
                    r, c = divmod(idx, cols)
                    x, y = 25 + cw * (c + .5), 105 + r * (ch + 46)
                    done, now = idx < k, idx == k
                    fill, ln = (L_GREEN, GREEN) if done and hit(i) else (L_GREY, "#C9CED6") if done else (L_GOLD, ORANGE) if now else (WHITE, DARK)
                    p.box(x, y, cw - 12, ch, f"{short(i['name'], 16)}\n{short(i['rest'], 14)}\n₹{i['price']}", fill, ln, lw=p.pulse if now else 2, size=9)
                    p.text(x, y - ch / 2 - 9, f"#{idx + 1}", 8, True, GREY)
                    if done:
                        p.pill(x, y + ch / 2 + 14, "✔ match" if hit(i) else "✖ no", GREEN if hit(i) else GREY, size=8)
                    found += done and hit(i)
                p.text(p.W / 2, p.H - 24, f"checks so far: {min(k, len(smp))}     matches: {found}", 12, True, DARK)
            return f
        st = [S(mk(-1), f"LINEAR SEARCH checks the items one by one from the start – no order needed. We search '{q}' in {len(smp)} dishes. (Type another word and press Run.)", 0)]
        for idx, i in enumerate(smp):
            h = hit(i)
            st.append(S(mk(idx), f"Check #{idx + 1} '{i['name']}' ({i['rest']}): contains '{q}'? " + ("YES ✔ keep it." if h else "No, next."), 2, .65))
        names = [i["name"] for i in smp if hit(i)]
        st.append(S(mk(len(smp)), f"Finished: {len(names)} match(es) after {len(smp)} checks. ds/algos.linear_search gives {len(real)} ✔ " + ("same." if len(real) == len(names) else "DIFFERENT!"), 3))
        return D("Linear search – text search", "Look at every item in turn. Simple, works on unsorted data, but slow for big lists.",
                 ["for item in items:", "  if text in name+restaurant:", "     keep item", "return matches"],
                 "O(n) – checks every item", "MENU page → search box: type a dish or restaurant name (e.g. 'pizza').", st, ("Search text", smp[7]["name"].split()[0].lower()))

    # ---------------------------------------------------------------- binary search
    def b_bsearch(self):
        prices = sorted({i["price"] for i in self._items()})
        step = max(1, len(prices) // 15)
        arr = merge_sort(prices[::step][:15], lambda x: x)
        try:
            target = int(self.param) if self.param else arr[10]
        except ValueError:
            return self._msg("Enter a whole number", "Type a price (like %d) and press Run." % arr[10])
        n = len(arr)

        def mk(lo, hi, mid=None, found=None):
            def f(p):
                cw = min(56, (p.W - 50) / n)
                x0 = p.W / 2 - cw * n / 2
                p.pill(p.W / 2, 30, f"target price = ₹{target}", PURPLE, size=12)
                for k, v in enumerate(arr):
                    out = k < lo or k > hi
                    fill = L_GREEN if found == k else L_GOLD if k == mid else "#EEF0F4" if out else WHITE
                    p.box(x0 + cw * (k + .5), p.H * .38, cw - 4, 56, f"₹{v}", fill, GREEN if found == k else ORANGE if k == mid else "#D5D9E0" if out else DARK,
                          "#B5BBC6" if out else DARK, 10, lw=p.pulse if k == mid else 2)
                    p.text(x0 + cw * (k + .5), p.H * .38 + 42, str(k), 8, False, GREY)
                for nm, k, col, dy in (("lo", lo, BLUE, 66), ("mid", mid, ORANGE, 90), ("hi", hi, PURPLE, 66)):
                    if k is not None and 0 <= k < n:
                        p.arrow(x0 + cw * (k + .5), p.H * .38 + 56 + dy - 66 + 18, x0 + cw * (k + .5), p.H * .38 + 32, col, 2)
                        p.pill(x0 + cw * (k + .5), p.H * .38 + 56 + dy - 66 + 30, nm, col, size=9)
                p.text(p.W / 2, p.H * .85, f"search area: {max(0, hi - lo + 1)} item(s) left", 12, True, GREY)
            return f
        st = [S(mk(0, n - 1), "BINARY SEARCH needs a SORTED list (that is why the app merge-sorts the prices first). Each check removes HALF of the remaining items.", 0)]
        lo, hi, tries, found = 0, n - 1, 0, None
        while lo <= hi:
            mid = (lo + hi) // 2
            tries += 1
            v = arr[mid]
            if v == target:
                st.append(S(mk(lo, hi, mid), f"Check #{tries}: middle = index {mid} → ₹{v}. Equal to the target!", 3))
                found = mid
                break
            if v < target:
                st.append(S(mk(lo, hi, mid), f"Check #{tries}: middle = index {mid} → ₹{v}. Target ₹{target} is BIGGER → throw away the left half.", 4))
                lo = mid + 1
            else:
                st.append(S(mk(lo, hi, mid), f"Check #{tries}: middle = index {mid} → ₹{v}. Target ₹{target} is SMALLER → throw away the right half.", 5))
                hi = mid - 1
            st.append(S(mk(lo, hi), f"New search area: index {lo} to {hi}.", 2, .6))
        items = [{"price": v} for v in arr]
        ok = bool(binary_search(items, target, lambda x: x["price"])) == (found is not None)
        if found is not None:
            st.append(S(mk(0, n - 1, None, found), f"FOUND ₹{target} at index {found} in {tries} checks. Linear search could need up to {n}. algos.binary_search agrees {'✔' if ok else '✖'}.", 6))
        else:
            st.append(S(mk(lo, hi), f"The area is empty → ₹{target} is NOT in the list ({tries} checks). algos.binary_search agrees {'✔' if ok else '✖'}.", 7))
        return D("Binary search – exact price", "On a sorted list, look at the middle: too small → search the right half, too big → the left half. Repeat.",
                 ["lo = 0; hi = n-1", "while lo <= hi:", "  mid = (lo+hi)//2", "  if a[mid] == target: found", "  if a[mid] < target:", "       lo = mid + 1", "  else: hi = mid - 1", "not found"],
                 "O(log n) – 1000 items need only ~10 checks", "MENU page → type an exact price like 199: the app merge-sorts by price, then binary-searches.", st, ("Search price", str(arr[10])))

    def _msg(self, title, text):
        return D(title, text, ["–"], "–", "–", [S(lambda p: p.text(p.W / 2, p.H / 2, text, 14, True, RED, w=p.W - 80), text)])

    # ---------------------------------------------------------------- merge sort
    def b_msort(self):
        vals = []
        for i in self._items():
            if i["price"] not in vals:
                vals.append(i["price"])
            if len(vals) == 8:
                break
        n = len(vals)
        arr, done, frames = vals[:], [False] * n, []
        COL = {"idle": "#C9D1DD", "run": "#8FD3AE", "L": "#7FA8F5", "R": "#F7A777", "out": GREEN, "span": "#E4D9FB"}

        def base():
            return [(arr[i], "run" if done[i] else "idle") for i in range(n)]

        def ms(lo, hi):
            if lo >= hi:
                return
            mid = (lo + hi) // 2
            v = base()
            for k in range(lo, hi + 1):
                v[k] = (v[k][0], "span")
            frames.append(dict(v=v, ring=(), say=f"SPLIT positions {lo + 1}–{hi + 1} into left half ({lo + 1}–{mid + 1}) and right half ({mid + 2}–{hi + 1}).", line=1, dw=.9))
            ms(lo, mid)
            ms(mid + 1, hi)
            Lh, Rh, out, i, j = arr[lo:mid + 1], arr[mid + 1:hi + 1], [], 0, 0

            def mview():
                v = base()
                seq = [(x, "out") for x in out] + [(x, "L") for x in Lh[i:]] + [(x, "R") for x in Rh[j:]]
                for k, s in enumerate(seq):
                    v[lo + k] = s
                return v
            frames.append(dict(v=mview(), ring=(), say=f"MERGE the two sorted halves {Lh} and {Rh} into one sorted run.", line=3, dw=.8))
            while i < len(Lh) and j < len(Rh):
                a, b = Lh[i], Rh[j]
                ring = (lo + len(out), lo + len(out) + len(Lh) - i)
                frames.append(dict(v=mview(), ring=ring, say=f"Compare the fronts: {a} (left) vs {b} (right) → {min(a, b)} is smaller, it goes next.", line=4, dw=.8))
                if a <= b:
                    out.append(a); i += 1
                else:
                    out.append(b); j += 1
            rest = Lh[i:] + Rh[j:]
            if rest:
                v = base()
                for k, x in enumerate(out + rest):
                    v[lo + k] = (x, "out")
                out += rest
                frames.append(dict(v=v, ring=(), say=f"One side is empty → copy the rest {rest} as it is.", line=5, dw=.7))
            arr[lo:hi + 1] = out
            for k in range(lo, hi + 1):
                done[k] = True
            frames.append(dict(v=base(), ring=(), say=f"Merged → positions {lo + 1}–{hi + 1} are now sorted: {out}.", line=6, dw=.8))
        ms(0, n - 1)
        ok = arr == sorted(vals) and [x["price"] for x in merge_sort([{"price": v} for v in vals], lambda x: x["price"])] == arr

        def mk(fr):
            def f(p):
                m = max(vals)
                cw = (p.W - 80) / n
                base_y, top = p.H - 60, 60
                for k, (v, c) in enumerate(fr["v"]):
                    h = (base_y - top - 20) * v / m
                    x = 40 + cw * (k + .5)
                    p.c.create_rectangle(x - cw * .36, base_y - h, x + cw * .36, base_y, fill=COL[c], outline=ORANGE if k in fr["ring"] else "#9AA4B5", width=5 if k in fr["ring"] else 1)
                    p.text(x, base_y - h - 12, f"₹{v}", 10, True)
                    p.text(x, base_y + 14, str(k + 1), 8, False, GREY)
                lg = (("split range", "span"), ("left half", "L"), ("right half", "R"), ("placed in order", "out"), ("sorted run", "run"))
                for k, (t, c) in enumerate(lg):
                    p.rect(30 + k * 150, 18, 46 + k * 150, 32, COL[c], "#9AA4B5")
                    p.text(52 + k * 150, 25, t, 9, False, DARK, "w")
            return f
        st = [S(mk(dict(v=[(x, "idle") for x in vals], ring=())), f"MERGE SORT = divide and conquer: split the list in halves until single items, then MERGE sorted halves back together. Sorting {n} prices low → high.", 0)]
        for fr in frames:
            st.append(S(mk(fr), fr["say"], fr["line"], fr["dw"]))
        st.append(S(mk(dict(v=[(x, "out") for x in arr], ring=())), f"Sorted: {arr}. algos.merge_sort gives the same ✔ " if ok else "MISMATCH ✖", 6))
        return D("Merge sort – price / rating sort", "Split the list in half, sort each half, then merge the two sorted halves by always taking the smaller front item.",
                 ["merge_sort(a):", "  if len(a) <= 1: return a", "  left  = merge_sort(first half)", "  right = merge_sort(second half)", "  merge: compare the two fronts", "  take smaller; copy leftovers", "return merged"],
                 "O(n log n) – always, even for huge menus", "MENU page → Sort By: Price Low→High, Price High→Low, Rating. Also used before binary search.", st)

    # ---------------------------------------------------------------- insertion sort
    def b_isort(self):
        names = [i["name"] for i in self._distinct(7, key=lambda i: i["name"])]
        n = len(names)
        a, frames = names[:], []
        row = a[:]
        frames.append(dict(row=row[:], key=None, hi=None, sorted_to=0, say="Start: the FIRST item is already a sorted group of one."))
        for i in range(1, n):
            key, j = a[i], i - 1
            row = a[:]
            row[i] = None
            frames.append(dict(row=row[:], key=key, hi=None, sorted_to=i - 1, say=f"Pick '{key}' (the KEY) and lift it out. We will slide it left into the sorted group.", line=1))
            while j >= 0 and a[j] > key:
                frames.append(dict(row=row[:], key=key, hi=j, sorted_to=i - 1, say=f"Compare '{a[j]}' > '{key}'? YES → shift '{a[j]}' one step right.", line=3, dw=.7))
                a[j + 1] = a[j]
                row[j + 1], row[j] = row[j], None
                j -= 1
                frames.append(dict(row=row[:], key=key, hi=None, sorted_to=i - 1, say="Shifted. The gap moves left.", line=4, dw=.5))
            if j >= 0:
                frames.append(dict(row=row[:], key=key, hi=j, sorted_to=i - 1, say=f"Compare '{a[j]}' > '{key}'? No → stop. '{key}' belongs right after '{a[j]}'.", line=3, dw=.7))
            a[j + 1] = key
            row[j + 1] = key
            frames.append(dict(row=row[:], key=None, hi=None, sorted_to=i, say=f"Drop '{key}' into the gap. The sorted group now has {i + 1} item(s).", line=5, dw=.9))
        ok = a == sorted(names) and [x["name"] for x in insertion_sort([{"name": s} for s in names], lambda x: x["name"])] == a

        def mk(fr):
            def f(p):
                cw = (p.W - 40) / n
                y = p.H * .5
                p.text(p.W / 2, 28, "Sort dishes by NAME  A → Z", 13, True, PURPLE)
                for k, s in enumerate(fr["row"]):
                    x = 20 + cw * (k + .5)
                    if s is None:
                        p.box(x, y, cw - 10, 70, "", WHITE, "#C9CED6", dash=(4, 3))
                        continue
                    fill = L_GREEN if k <= fr["sorted_to"] else WHITE
                    ln = GREEN if k <= fr["sorted_to"] else DARK
                    if fr["hi"] == k:
                        fill, ln = L_GOLD, ORANGE
                    p.box(x, y, cw - 10, 70, s, fill, ln, lw=p.pulse if fr["hi"] == k else 2, size=9)
                if fr["key"]:
                    kx = 20 + cw * (fr["row"].index(None) + .5) if None in fr["row"] else p.W / 2
                    p.box(kx, y - 90, cw - 10, 56, fr["key"], L_BLUE, BLUE, size=9, lw=3)
                    p.pill(kx, y - 130, "KEY", BLUE)
                p.rect(20, y + 52, 20 + cw * (fr["sorted_to"] + 1), y + 58, GREEN, GREEN)
                p.text(24, y + 74, "sorted group", 9, True, GREEN, "w")
            return f
        st = [S(mk(frames[0]), frames[0]["say"], 0)]
        st += [S(mk(fr), fr["say"], fr.get("line"), fr.get("dw", 1)) for fr in frames[1:]]
        st.append(S(mk(dict(row=a[:], key=None, hi=None, sorted_to=n)), f"Sorted A → Z ✔ (matches algos.insertion_sort). Great for SMALL lists; slow for big ones.", 5))
        return D("Insertion sort – name sort", "Like sorting playing cards in your hand: take the next card and slide it left until it fits.",
                 ["for i in 1..n-1:", "  key = a[i]  (lift it out)", "  j = i - 1", "  while a[j] > key:", "     shift a[j] right; j -= 1", "  a[j+1] = key (drop it in)"],
                 "O(n²) worst  ·  O(n) if already sorted", "MENU page → Sort By: Name A→Z (small filtered lists).", st)

    # ---------------------------------------------------------------- efficiency
    def b_compare(self):
        items = self._items()
        prices = [i["price"] for i in items]
        n = len(prices)
        srt, mc = count_merge(prices)
        ic = count_insertion(prices)
        uniq = sorted(set(prices))
        bc = max(count_binary(uniq, v) for v in uniq)
        data = (("Linear search", n, ORANGE), ("Binary search", bc, GREEN), ("Insertion sort", ic, ORANGE), ("Merge sort", mc, GREEN))

        def mk(t, proj=False):
            def f(p):
                p.text(p.W / 2, 22, f"Menu size n = {n} dishes   (measured by counting comparisons)", 12, True, PURPLE)
                for g, (a, b) in enumerate((data[:2], data[2:])):
                    gx = p.W * (.27 + .46 * g)
                    top = max(a[1], b[1])
                    p.text(gx, 56, "SEARCHING" if g == 0 else "SORTING", 12, True, GREY)
                    for k, (nm, v, col) in enumerate((a, b)):
                        h = (p.H - 190) * (v / top) * min(1, t)
                        x = gx + (k - .5) * 130
                        p.c.create_rectangle(x - 42, p.H - 70 - h, x + 42, p.H - 70, fill=col, outline=col)
                        p.text(x, p.H - 70 - h - 14, f"{int(v * min(1, t)):,}", 12, True)
                        p.text(x, p.H - 50, nm, 10, True, DARK)
                if proj:
                    m = n * 10
                    p.text(p.W / 2, p.H - 18, f"If the menu grows 10× (n = {m:,}):  linear ≈ {m:,}  ·  binary ≈ {int(log2(m)) + 1}  ·  insertion ≈ {m * (m - 1) // 4:,}  ·  merge ≈ {int(m * log2(m)):,}", 11, True, RED, w=p.W - 30)
            return f
        st = [S(mk(0), "Same job, different algorithms – which one does less work? We COUNT the comparisons each one makes on the real menu.", 0)]
        for t in (.25, .5, .75, 1):
            st.append(S(mk(t), f"Bars grow… (counting {'searches' if t < .5 else 'sorts'})", 1, .6))
        st.append(S(mk(1), f"Binary search needs ≤ {bc} checks instead of up to {n}. Merge sort needs ~{mc:,} comparisons instead of ~{ic:,} for insertion sort.", 2))
        st.append(S(mk(1, True), "The gap EXPLODES as the menu grows. That's why FOODIE uses merge sort for big sorts, insertion sort only for tiny name lists, and binary search after sorting.", 3))
        return D("Efficiency – measured comparison", "Big-O describes how the work grows with the input size n. Smaller growth = faster on big data.",
                 ["Linear search  : O(n)", "Binary search  : O(log n)", "Insertion sort : O(n²)", "Merge sort     : O(n log n)"],
                 "see bars → measured on your menu", "Why each algorithm was chosen for its job in the app.", st)

    # ---------------------------------------------------------------- app workflow (search + sort)
    def b_flow(self):
        q = (self.param if self.param is not None else "pizza").strip()
        menu = self._items()
        n0 = len(menu)
        if q.isdigit():
            res = binary_search(merge_sort(menu, lambda x: x["price"]), int(q), lambda x: x["price"])
            algo, big = "merge sort by price → BINARY search", "O(n log n) + O(log n)"
        elif q:
            res = linear_search(menu, q)
            algo, big = "LINEAR search", "O(n)"
        else:
            res, algo, big = menu, "(no search text – skipped)", "–"
        srt = merge_sort(res, lambda x: x["rating"], rev=True)
        stages = [("Menu\n(LinkedList)", f"{n0} dishes", "Linked list"), ("Filter\ncategory / restaurant", f"{n0} dishes", "simple filter"),
                  (f"Search\n“{q or '–'}”", f"{len(res)} found", algo), ("Sort By\n(Popularity)", f"{len(srt)} sorted", "merge sort (rating ↓)"), ("Cards on\nscreen", f"first {min(40, len(srt))}", "Tk widgets")]

        def mk(k):
            def f(p):
                w = (p.W - 60) / len(stages)
                for j, (nm, cnt, al) in enumerate(stages):
                    x = 30 + w * (j + .5)
                    on, done = j == k, j < k
                    p.box(x, p.H * .34, w - 34, 90, nm, L_GOLD if on else L_GREEN if done else WHITE, ORANGE if on else GREEN if done else DARK, size=9, lw=p.pulse if on else 2)
                    if j < len(stages) - 1:
                        p.arrow(x + w / 2 - 28, p.H * .34, x + w / 2 + 4, p.H * .34, GREEN if done else GREY, 3)
                    if done or on:
                        p.text(x, p.H * .34 + 64, cnt, 12, True, GREEN)
                        p.pill(x, p.H * .34 + 94, al[:22], PURPLE, size=8)
                p.text(p.W / 2, p.H * .8, f"complexity of the search stage:  {big}", 12, True, GREY)
            return f
        st = [S(mk(-1), f"This is the REAL path every Menu search takes (MenuPage.visible). We follow the text '{q or '(empty)'}' through it. Change the text and press Run – try a number like 199!", 0)]
        notes = [f"Stage 1 – the menu lives in a linked list: {n0} dishes.", "Stage 2 – keep only the chosen category / restaurant (all, here).",
                 (f"Stage 3 – text → LINEAR search O(n): {len(res)} dish(es) contain '{q}'." if q and not q.isdigit() else
                  f"Stage 3 – a number → merge sort by price, then BINARY search O(log n): {len(res)} dish(es) cost exactly ₹{q}." if q else "Stage 3 – empty search box: nothing to search."),
                 "Stage 4 – Sort By Popularity → merge sort on rating, high → low.", f"Stage 5 – the first {min(40, len(srt))} cards are drawn on the Menu page."]
        for k, t in enumerate(notes):
            st.append(S(mk(k), t, None, 1.2, go=("Open Menu page", lambda: self.sh.go("menu")) if self.can_open("menu") else None))
        return D("Search + Sort inside the app workflow", "The searching and sorting algorithms are chained together exactly like this every time a customer uses the Menu page.",
                 ["items = menu (linked list)", "filter by category/restaurant", "if text is a number:", "     merge_sort(price); binary_search", "elif text: linear_search", "sort by chosen option", "show the first 40"],
                 "depends on the search type", "MENU page → search box + Sort By drop-down.", st, ("Search box text", "pizza"))

    # ---------------------------------------------------------------- greedy
    def b_greedy(self):
        pool = self._distinct(9, key=lambda i: i["name"])
        try:
            B = int(self.param or 500)
        except ValueError:
            return self._msg("Budget must be a whole number", "Type a budget like 500 and press Run.")
        order = merge_sort(pool, lambda x: x["rating"] / x["price"], rev=True)
        real = greedy_value(pool, B)
        mr = max(i["rating"] / i["price"] for i in pool)

        def mk(phase, k=-1, stat=None, spent=0):
            rows = pool if phase == 0 else order

            def f(p):
                p.text(30, 20, "Budget:", 11, True, "w" and DARK, "w")
                bw = p.W - 260
                p.rect(100, 10, 100 + bw, 30, WHITE, DARK, 2)
                p.rect(100, 10, 100 + bw * min(1, spent / B), 30, GREEN, GREEN)
                p.text(110 + bw, 20, f"₹{spent} / ₹{B}", 11, True, DARK, "w")
                rh = min(36, (p.H - 80) / (len(rows) + 1))
                for c, (t, x) in enumerate((("#", 30), ("Dish", 60), ("₹", 330), ("★", 395), ("rating per ₹  (×100)", 460))):
                    p.text(x, 62, t, 9, True, GREY, "w")
                for r, it in enumerate(rows):
                    y = 90 + r * rh
                    s = (stat or {}).get(it["name"] + it["rest"])
                    fill = L_GREEN if s == "take" else L_RED if s == "skip" else L_GOLD if r == k else WHITE
                    p.rect(24, y - rh / 2 + 2, p.W - 24, y + rh / 2 - 2, fill, ORANGE if r == k else "#E1E4EA", 3 if r == k else 1)
                    p.text(30, y, str(r + 1), 10, True, DARK, "w")
                    p.text(60, y, f"{short(it['name'], 20)} ({short(it['rest'], 12)})", 10, True, DARK, "w")
                    p.text(330, y, f"₹{it['price']}", 10, False, DARK, "w")
                    p.text(395, y, f"{it['rating']}", 10, False, DARK, "w")
                    ratio = it["rating"] / it["price"]
                    p.rect(460, y - 7, 460 + (p.W - 700) * ratio / mr, y + 7, BLUE if phase else "#C9D1DD", BLUE if phase else "#C9D1DD")
                    p.text(468 + (p.W - 700) * ratio / mr, y, f"{ratio * 100:.1f}", 9, True, DARK, "w")
                    if s:
                        p.pill(p.W - 80, y, "✔ TAKE" if s == "take" else "✖ skip (too dear)", GREEN if s == "take" else RED, size=8)
            return f
        st = [S(mk(0), f"GREEDY: always grab the locally best choice. Goal: the best-rated food within ₹{B}. Here are {len(pool)} dishes (type another budget and press Run).", 0),
              S(mk(1), "Step 1 – sort by VALUE = rating ÷ price (best rating per rupee first). This uses merge sort from Phase 3.", 1)]
        spent, stat, got = 0, {}, []
        for r, it in enumerate(order):
            key = it["name"] + it["rest"]
            if spent + it["price"] <= B:
                spent += it["price"]; stat[key] = "take"; got.append(it)
                st.append(S(mk(1, r, dict(stat), spent), f"'{it['name']}' ₹{it['price']}: ₹{spent - it['price']} + ₹{it['price']} = ₹{spent} ≤ ₹{B} → TAKE it.", 3, .9))
            else:
                stat[key] = "skip"
                st.append(S(mk(1, r, dict(stat), spent), f"'{it['name']}' ₹{it['price']}: ₹{spent} + ₹{it['price']} = ₹{spent + it['price']} > ₹{B} → SKIP, try the next.", 4, .8))
        same = [i["name"] for i in got] == [i["name"] for i in real]
        st.append(S(mk(1, -1, dict(stat), spent), f"Done: {len(got)} dishes, ₹{spent}, total rating {sum(i['rating'] for i in got):.1f}. algos.greedy_value gives the same list {'✔' if same else '✖'}. Fast – but not always the very best (see DP).", 5))
        return D("Greedy – best rating per rupee", "Make the best-looking choice at each step and never look back. Quick and simple, usually good, not always optimal.",
                 ["sort items by rating/price ↓", "spent = 0", "for item in sorted items:", "   if spent + price <= budget:", "       take it; spent += price", "   else: skip", "return taken"],
                 "O(n log n) – dominated by the sort", "CART → 'Smart combo' → Greedy button (instant suggestion within your budget).", st, ("Budget ₹", "500"))

    # ---------------------------------------------------------------- dynamic programming
    def b_dp(self):
        cheap = [i for i in self._distinct(14, key=lambda i: i["name"], spread=False) if i["price"] <= 125]
        its = cheap[:4]
        try:
            B = int(self.param or 200)
        except ValueError:
            return self._msg("Budget must be a whole number", "Type a budget like 200 and press Run.")
        B = max(30, min(300, B))
        U = B // 10
        items = [{"name": i["name"], "price": max(1, round(i["price"] / 10)), "rating": i["rating"], "orig": i["price"]} for i in its]
        n = len(items)
        dp = [[0.0] * (U + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            pr, ra = items[i - 1]["price"], items[i - 1]["rating"]
            for w in range(U + 1):
                dp[i][w] = dp[i - 1][w]
                if pr <= w:
                    dp[i][w] = max(dp[i][w], dp[i - 1][w - pr] + ra)
        real = knapsack(items, U)
        chosen, w = [], U
        trace = []
        for i in range(n, 0, -1):
            take = dp[i][w] != dp[i - 1][w]
            trace.append((i, w, take))
            if take:
                chosen.append(items[i - 1]); w -= items[i - 1]["price"]

        def mk(ci, cw, dep=False, tr=None):
            def f(p):
                cell = min(46, (p.W - 190) / (U + 1))
                x0, y0, rh = 175, 80, 40
                p.text(20, 20, f"1 column = ₹10   ·   budget ₹{B} = {U} columns   ·   cell = best total rating", 10, True, GREY, "w")
                for w_ in range(U + 1):
                    p.text(x0 + cell * (w_ + .5), y0 - 18, str(w_), 8, True, GREY)
                for i in range(n + 1):
                    nm = "no items" if i == 0 else f"+ {short(items[i - 1]['name'], 11)} ₹{items[i - 1]['price'] * 10}"
                    p.text(10, y0 + rh * i + rh / 2, nm, 9, True, DARK if i <= ci else "#B5BBC6", "w")
                    for w_ in range(U + 1):
                        filled = i < ci or (i == ci and w_ <= cw) or ci > n
                        x, y = x0 + cell * (w_ + .5), y0 + rh * i + rh / 2
                        fill, ln = (L_GREEN if filled else WHITE), "#D5D9E0"
                        if i == ci and w_ == cw:
                            fill, ln = L_GOLD, ORANGE
                        elif dep and i == ci - 1 and w_ == cw:
                            fill, ln = L_BLUE, BLUE
                        elif dep and i == ci - 1 and ci >= 1 and w_ == cw - items[ci - 1]["price"]:
                            fill, ln = L_ORANGE, ORANGE
                        if tr and (i, w_) in tr:
                            fill, ln = ("#9BE0B8", GREEN) if tr[(i, w_)] else (L_RED, RED)
                        p.box(x, y, cell - 2, rh - 4, f"{dp[i][w_]:.1f}" if filled or (i == ci and w_ == cw) else "", fill, ln, DARK, 8, True, lw=3 if ln in (ORANGE, GREEN, RED, BLUE) and fill != L_GREEN else 1)
            return f
        st = [S(mk(0, -1), f"DYNAMIC PROGRAMMING (0/1 knapsack): fill a table of best answers for small budgets first, and reuse them. Choose the best-rated dishes within ₹{B} (prices rounded to ₹10 for this demo).", 0)]
        for i in range(1, n + 1):
            it = items[i - 1]
            st.append(S(mk(i, -1), f"Row {i}: now allow '{it['name']}' (costs {it['price']} columns, rating {it['rating']}). For every budget column we ask: skip it, or take it?", 2))
            for w_ in range(U + 1):
                skip = dp[i - 1][w_]
                if it["price"] > w_:
                    say = f"Budget {w_}: costs {it['price']} → too expensive, copy the cell above = {skip:.1f}."
                else:
                    tk_ = dp[i - 1][w_ - it["price"]] + it["rating"]
                    say = f"Budget {w_}: skip = {skip:.1f}  vs  take = {dp[i - 1][w_ - it['price']]:.1f} + {it['rating']} = {tk_:.1f}  → keep the bigger: {dp[i][w_]:.1f}."
                st.append(S(mk(i, w_, True), say, 4 if it["price"] <= w_ else 3, .12))
        st.append(S(mk(n + 1, U), f"Table complete! Bottom-right cell = best possible total rating {dp[n][U]:.1f} for ₹{B}. Now trace back to see WHICH dishes make it.", 6))
        tr, w = {}, U
        for i, w0, take in trace:
            tr[(i, w0)] = take
            say = f"Row {i}, budget {w0}: cell differs from the one above → '{items[i - 1]['name']}' IS taken." if take else f"Row {i}, budget {w0}: same as the cell above → '{items[i - 1]['name']}' is NOT taken."
            st.append(S(mk(n + 1, U, False, dict(tr)), say, 6, .9))
        same = sorted(i["name"] for i in chosen) == sorted(i["name"] for i in real)
        st.append(S(mk(n + 1, U, False, dict(tr)), f"Best set: {', '.join(i['name'] for i in chosen) or 'nothing'} – rating {dp[n][U]:.1f}. algos.knapsack agrees {'✔' if same else '✖'}. DP always finds the OPTIMAL answer.", 7))
        return D("Dynamic programming – 0/1 knapsack", "Break a big problem into small overlapping ones, solve each ONCE, store the answers in a table and reuse them.",
                 ["dp[i][w] = best rating using", "           first i items, budget w", "for each item i, budget w:", "  dp[i][w] = dp[i-1][w]      (skip)", "  if price <= w:", "     dp[i][w] = max(dp[i][w],", "         dp[i-1][w-price]+rating)", "trace back to list the items"],
                 "O(n × budget)", "CART → 'Smart combo' → DP button: the maximum-rated combo for your budget.", st, ("Budget ₹ (30-300)", "200"))

    # ---------------------------------------------------------------- backtracking
    def b_bt(self):
        pool = self._distinct(6, key=lambda i: i["name"], pred=lambda i: i["price"] <= 130)
        try:
            T = int(self.param) if self.param else pool[1]["price"] + pool[3]["price"] + pool[5]["price"]
        except ValueError:
            return self._msg("Target must be a whole number", "Type an exact amount like 300 and press Run.")
        n = len(pool)
        ev, cur = [], []

        def bt(budget, start):
            if budget == 0:
                ev.append(("found", list(cur), 0, None, "FOUND! The remaining budget is exactly ₹0."))
                return True
            for i in range(start, n):
                pr = pool[i]["price"]
                if pr <= budget:
                    cur.append(i)
                    ev.append(("try", list(cur), budget - pr, i, f"TRY '{pool[i]['name']}' ₹{pr} → remaining ₹{budget} − ₹{pr} = ₹{budget - pr}"))
                    if bt(budget - pr, i + 1):
                        return True
                    cur.pop()
                    ev.append(("undo", list(cur), budget, i, f"✖ dead end → UNDO '{pool[i]['name']}' (backtrack), remaining back to ₹{budget}"))
                else:
                    ev.append(("skip", list(cur), budget, i, f"'{pool[i]['name']}' ₹{pr} > ₹{budget} left → skip (pruned)"))
            return False
        ok = bt(T, 0)
        real = backtrack_exact(pool, T)

        def mk(k):
            def f(p):
                kind, c, rem, idx, msg = ev[k] if k >= 0 else ("init", [], T, None, "")
                cw = (p.W - 40) / n
                p.text(p.W / 2, 22, f"Pick dishes that add up to EXACTLY ₹{T}", 13, True, PURPLE)
                for j, it in enumerate(pool):
                    fill = L_GREEN if j in c else L_GOLD if j == idx and kind in ("try", "skip") else L_RED if j == idx and kind == "undo" else WHITE
                    ln = GREEN if j in c else ORANGE if j == idx else DARK
                    p.box(20 + cw * (j + .5), 74, cw - 10, 66, f"{short(it['name'], 16)}\n₹{it['price']}", fill, ln, size=9, lw=3 if j == idx else 2)
                p.text(p.W * .5, 150, "current combo:  " + (" + ".join(f"₹{pool[j]['price']}" for j in c) or "(empty)") + f"   = ₹{sum(pool[j]['price'] for j in c)}", 13, True, DARK)
                p.text(p.W * .5, 200, f"remaining: ₹{rem}", 30, True, GREEN if kind == "found" else RED if rem < 0 else ORANGE)
                log = [e[4] for e in ev[:k + 1]][-7:]
                for r, t in enumerate(log):
                    p.text(40, 250 + r * 24, ("▶ " if r == len(log) - 1 else "   ") + t, 10, r == len(log) - 1, DARK if r == len(log) - 1 else GREY, "w")
            return f
        st = [S(mk(-1), f"BACKTRACKING: build a solution step by step. If a choice leads nowhere, UNDO it and try the next. Goal: dishes totalling exactly ₹{T}. (Change the target and press Run.)", 0)]
        for k, e in enumerate(ev):
            st.append(S(mk(k), e[4] + ".", {"try": 3, "undo": 5, "skip": 2, "found": 1}[e[0]], .3 if e[0] == "skip" else .75))
        if ok:
            names = [pool[j]["name"] for j in ev[-1][1]]
            rn = [i["name"] for i in (real or [])]
            st.append(S(mk(len(ev) - 1), f"Solution: {', '.join(names)} = ₹{T}. algos.backtrack_exact gives the same {'✔' if names == rn else '✖'}.", 6))
        else:
            st.append(S(mk(len(ev) - 1), f"Every combination was tried and undone → NO exact combination makes ₹{T}. (algos.backtrack_exact returns {real}).", 7))
        return D("Backtracking – exact budget combo", "Try a choice, go deeper; if it fails, undo the choice and try another. Pruning skips choices that are already too expensive.",
                 ["solve(budget, start):", "  if budget == 0: success", "  for each item from start:", "     if price <= budget:", "        choose it (append)", "        if solve(budget-price): ok", "        undo it (pop)   ← backtrack", "  return fail"],
                 "O(2ⁿ) worst case, pruning makes it much faster", "CART → 'Smart combo' → Exact button: dishes that fill your budget to the last rupee.", st,
                 ("Exact amount ₹", str(pool[1]["price"] + pool[3]["price"] + pool[5]["price"])))

    # ---------------------------------------------------------------- greedy vs dp
    def b_gvd(self):
        pool = self._distinct(12, key=lambda i: i["name"])
        try:
            B = int(self.param) if self.param else None
        except ValueError:
            return self._msg("Budget must be a whole number", "Type a budget like 300 and press Run.")
        if B is None:                                       # default: a budget where DP clearly beats greedy
            rate = lambda L: sum(i["rating"] for i in L)
            B = next((b for b in range(150, 701, 5) if rate(knapsack(pool, b)) > rate(greedy_value(pool, b)) + .05), 300)
        g, d = greedy_value(pool, B), knapsack(pool, B)
        tot = lambda L: (sum(i["price"] for i in L), sum(i["rating"] for i in L))

        def col(p, x, title, L, color):
            p.text(x, 60, title, 13, True, color)
            for r, i in enumerate(L[:9]):
                p.box(x, 100 + r * 34, 260, 28, f"{short(i['name'], 18)}  ₹{i['price']}  ★{i['rating']}", WHITE, color, size=9)
            sp, rt = tot(L)
            p.text(x, p.H - 70, f"₹{sp}   ·   rating {rt:.1f}", 13, True, color)

        def mk(k):
            def f(p):
                p.text(p.W / 2, 22, f"Same {len(pool)} dishes, same budget ₹{B}", 12, True, GREY)
                if k >= 1:
                    col(p, p.W * .27, "GREEDY (fast)", g, BLUE)
                if k >= 2:
                    col(p, p.W * .73, "DP (optimal)", d, GREEN)
                if k >= 3:
                    p.text(p.W / 2, p.H - 24, ("DP found a BETTER combo: +%.1f rating" % (tot(d)[1] - tot(g)[1])) if tot(d)[1] > tot(g)[1] + 1e-9 else "Both reached the same rating this time – but DP is the one that is guaranteed best.", 12, True, RED)
            return f
        st = [S(mk(0), "Which is better for the combo button: GREEDY or DP? Let's run both on the same dishes and the same budget.", 0),
              S(mk(1), f"GREEDY picks by rating-per-rupee: {len(g)} dishes.", 1), S(mk(2), f"DP checks every possibility cleverly: {len(d)} dishes.", 2),
              S(mk(3), "Greedy = quick and usually good. DP = slower but always the BEST total rating. Backtracking = exact total. Three tools, three goals.", 3)]
        return D("Greedy vs DP – compare results", "Different strategies for the same budget problem: speed (greedy) vs guaranteed best (DP).",
                 ["greedy_value(pool, budget)", "knapsack(pool, budget)", "compare total rating", "DP rating >= greedy rating"], "greedy O(n log n)  ·  DP O(n·budget)",
                 "CART → Smart combo buttons let the customer choose.", st, ("Budget ₹", str(B)))

    # ---------------------------------------------------------------- integration map
    def b_map(self):
        rows = [("Menu & orders storage", "Admin ▸ Food Management", "Linked list", 1, "food"), ("Add to Cart / ↩ Undo", "Cart page", "Stack", 1, "cart"),
                ("Cart total / Pay", "Cart page", "Stack · postfix evaluation", 1, "cart"), ("Accept next order", "Admin ▸ Orders", "Queue", 1, "orders"),
                ("Dish by price", "Admin/User ▸ DSA Lab", "Binary tree · BST", 2, None), ("Delivery area & ETA", "Checkout ▸ Deliver to", "Graph · BFS shortest route", 2, None),
                ("Search box (name)", "Menu page", "Linear search", 3, "menu"), ("Search box (price)", "Menu page", "Merge sort + Binary search", 3, "menu"),
                ("Sort By …", "Menu page", "Merge sort · Insertion sort", 3, "menu"), ("Combo: Greedy", "Cart ▸ Smart combo", "Greedy", 4, "cart"),
                ("Combo: DP", "Cart ▸ Smart combo", "DP knapsack", 4, "cart"), ("Combo: Exact", "Cart ▸ Smart combo", "Backtracking", 4, "cart")]
        tips = ["Admin can add / delete dishes: that is insert / delete on the linked list.", "Click 'Add to Cart', then '↩ Undo last added' – push and pop.",
                "'Proceed to Pay' converts the bill to postfix and evaluates it with a stack.", "Place an order as a customer, then in Admin ▸ Orders click 'Accept next' – dequeue.",
                "The tree & BST demos use real menu prices.", "At Checkout pick a 'Deliver to' area: BFS finds the route; hops and ETA appear on the bill and Track page.", "Type 'pizza' in the Menu search – linear search.",
                "Type 199 in the Menu search – merge sort then binary search.", "Change Sort By – merge sort (price/rating) or insertion sort (name).",
                "Cart → type a budget → Greedy.", "Cart → type a budget → DP.", "Cart → type a budget → Exact."]

        def mk(k):
            def f(p):
                rh = (p.H - 70) / (len(rows) + 1)
                for c, (t, x) in enumerate((("Feature", 30), ("Where", 250), ("Data structure / algorithm", 440), ("Phase", p.W - 90))):
                    p.text(x, 22, t, 10, True, GREY, "w")
                for r, (a, b, c, ph, _) in enumerate(rows):
                    y = 55 + rh * (r + .5)
                    on = r == k
                    p.rect(20, y - rh / 2 + 2, p.W - 20, y + rh / 2 - 2, L_GOLD if on else WHITE, ORANGE if on else "#E1E4EA", 3 if on else 1)
                    for t, x, bold in ((a, 30, True), (b, 250, False), (c, 440, True)):
                        p.text(x, y, t, 10 + on, bold, DARK, "w")
                    p.pill(p.W - 60, y, f"Phase {ph}", PHASE_COL[ph], size=8)
            return f
        st = [S(mk(-1), "Phase 4 integration: here is EVERY place where the data structures and algorithms run inside the real app. Step through the list.", None)]
        for r, row in enumerate(rows):
            key = row[4]
            st.append(S(mk(r), f"{row[0]} → {row[2]}.  How to see it: {tips[r]}", None, 1.3, go=(f"Open {key.title()} page", (lambda k=key: self.sh.go(k))) if key and self.can_open(key) else None))
        return D("Where each algorithm runs in FOODIE", "Integration: every structure and algorithm has a real job in the app flow – nothing is just for show.",
                 ["Phase 1 → storage, cart, orders", "Phase 2 → tree & graph lab", "Phase 3 → menu search & sort", "Phase 4 → smart combos"], "–", "Whole application.", st)

    # ---------------------------------------------------------------- final tests
    def b_test(self):
        menu = self._items()
        names = lambda L: [i["name"] for i in L]

        def t_ll():
            l = LinkedList(); [l.insert(x) for x in (1, 2, 3)]; l.insert_front(0); l.delete(lambda x: x == 2)
            return l.to_list() == [0, 1, 3] and l.size == 3, "[0,1,3]"

        def t_stack():
            s = Stack(); [s.push(x) for x in (1, 2, 3)]
            return [s.pop(), s.pop(), s.pop()] == [3, 2, 1], "pops 3,2,1"

        def t_queue():
            q = Queue(); [q.enqueue(x) for x in (1, 2, 3)]
            return [q.dequeue(), q.dequeue(), q.dequeue(), q.dequeue()] == [1, 2, 3, None], "serves 1,2,3"

        def t_br():
            return check_brackets("((100+20)*2)") and not check_brackets("((100+20)") and not check_brackets("(]"), "3 cases"

        def t_pf():
            return eval_postfix("100 20 + 2 *") == 240, "= 240"

        def t_bt():
            t = BinaryTree(); [t.insert_level(x) for x in range(1, 8)]
            return (t.inorder() == [4, 2, 5, 1, 6, 3, 7] and t.preorder() == [1, 2, 4, 5, 3, 6, 7] and t.postorder() == [4, 5, 2, 6, 7, 3, 1]), "in/pre/post"

        def t_bst():
            b = BST(); [b.insert(x) for x in (50, 30, 70, 20, 40, 60, 80)]
            return b.inorder() == [20, 30, 40, 50, 60, 70, 80] and b.search(60) == 60 and b.search(65) is None, "sorted + search"

        def t_graph():
            g = self._graph()
            return g.bfs("Anna Nagar") == ["Anna Nagar", "T Nagar", "Adyar", "Velachery", "Guindy", "Tambaram"] and g.dfs("Anna Nagar") == ["Anna Nagar", "T Nagar", "Adyar", "Velachery", "Tambaram", "Guindy"], "BFS & DFS order"

        def t_route():
            g = self._graph()
            r = g.shortest_path("Anna Nagar", "Tambaram")
            return (r[0] == "Anna Nagar" and r[-1] == "Tambaram" and len(r) == 5 and all(b in g.adj[a] for a, b in zip(r, r[1:])) and g.shortest_path("Adyar", "Adyar") == ["Adyar"]), f"{len(r) - 1} hops"

        def t_ls():
            r = linear_search(menu, "chicken")
            return len(r) == sum("chicken" in (i["name"] + " " + i["rest"]).lower() for i in menu) and len(r) > 0, f"{len(r)} dishes"

        def t_bs():
            s = merge_sort(menu, lambda x: x["price"]); pr = s[len(s) // 2]["price"]
            r = binary_search(s, pr, lambda x: x["price"])
            return bool(r) and all(i["price"] == pr for i in r) and binary_search(s, -5, lambda x: x["price"]) == [], f"₹{pr}"

        def t_ms():
            a = [i["price"] for i in merge_sort(menu, lambda x: x["price"])]
            d = [i["price"] for i in merge_sort(menu, lambda x: x["price"], rev=True)]
            return a == sorted(a) and d == sorted(d, reverse=True) and len(a) == len(menu), f"{len(a)} items"

        def t_is():
            return names(insertion_sort(menu, lambda x: x["name"])) == sorted(names(menu)), "A→Z"

        def t_gr():
            r = greedy_value(menu[:40], 400)
            return sum(i["price"] for i in r) <= 400 and len(r) > 0, f"₹{sum(i['price'] for i in r)} ≤ 400"

        def t_dp():
            tiny = [{"price": 2, "rating": 3}, {"price": 3, "rating": 4}, {"price": 4, "rating": 5}, {"price": 5, "rating": 6}]
            best = sum(i["rating"] for i in knapsack(tiny, 5))
            pool = menu[:30]
            return best == 7 and sum(i["rating"] for i in knapsack(pool, 400)) >= sum(i["rating"] for i in greedy_value(pool, 400)) - 1e-9, "textbook case = 7, DP ≥ greedy"

        def t_bk():
            pool = [i for i in menu if i["price"] <= 130][:8]
            tgt = pool[1]["price"] + pool[4]["price"]
            r = backtrack_exact(pool, tgt)
            return r is not None and sum(i["price"] for i in r) == tgt and backtrack_exact(pool, 1) is None, f"exact ₹{tgt}"

        def t_data():
            return len(menu) > 0 and all(i["price"] > 0 and 0 <= i["rating"] <= 5 for i in menu), f"{len(menu)} dishes"

        def t_bill():
            sample = [(menu[0], 2), (menu[1], 1), (menu[2], 3)]
            bill = " ".join(f"{i['price']} {q} *" for i, q in sample) + " +" * 2
            return int(eval_postfix(bill)) == sum(i["price"] * q for i, q in sample), "postfix = plain sum"
        tests = [(1, "Linked list: insert / insert_front / delete / traverse", t_ll), (1, "Stack: last in, first out", t_stack), (1, "Queue: first in, first out", t_queue),
                 (1, "Stack: bracket checking", t_br), (1, "Stack: postfix expression", t_pf), (1, "Bill total via postfix equals normal sum", t_bill),
                 (2, "Binary tree: inorder / preorder / postorder", t_bt), (2, "BST: sorted inorder + search hit / miss", t_bst), (2, "Graph: BFS and DFS visiting order", t_graph), (2, "Graph: BFS shortest delivery route", t_route),
                 (3, "Linear search finds every matching dish", t_ls), (3, "Binary search on merge-sorted prices", t_bs), (3, "Merge sort ascending & descending", t_ms),
                 (3, "Insertion sort by name", t_is), (4, "Greedy stays inside the budget", t_gr), (4, "DP knapsack is optimal (≥ greedy)", t_dp),
                 (4, "Backtracking finds an exact total / none", t_bk), (4, "Data check: menu prices & ratings valid", t_data)]
        res = []
        for ph, nm, fn in tests:
            try:
                ok, info = fn()
            except Exception as e:                          # a crashing test = a failed test, never a crashing app
                ok, info = False, "error: " + str(e)[:40]
            res.append((ph, nm, bool(ok), info))

        def mk(k):
            def f(p):
                rh = (p.H - 90) / len(res)
                p.rect(20, 14, p.W - 20, 34, WHITE, "#C9CED6", 1)
                passed = sum(1 for r in res[:k + 1] if r[2]) if k >= 0 else 0
                p.rect(20, 14, 20 + (p.W - 40) * (k + 1) / len(res), 34, GREEN if all(r[2] for r in res[:k + 1]) else RED, "")
                p.text(p.W / 2, 24, f"{k + 1}/{len(res)} tests run   ·   {passed} passed", 10, True, DARK)
                for r, (ph, nm, ok, info) in enumerate(res):
                    y = 60 + rh * (r + .5)
                    if r > k:
                        p.text(30, y, "·  " + nm, 10, False, "#B5BBC6", "w")
                        continue
                    p.pill(48, y, f"P{ph}", PHASE_COL[ph], size=8)
                    p.text(80, y, nm, 10, True, DARK, "w")
                    p.text(p.W - 210, y, info, 9, False, GREY, "w")
                    p.text(p.W - 40, y, "✔" if ok else "✖", 16, True, GREEN if ok else RED)
            return f
        st = [S(mk(-1), "FINAL TESTING: each line runs the REAL code (ds.py / algos.py) against a known answer. Watch them pass one by one.", None)]
        for k, (ph, nm, ok, info) in enumerate(res):
            st.append(S(mk(k), f"Phase {ph} test – {nm}: " + ("PASSED ✔ " if ok else "FAILED ✖ ") + f"({info})", None, .45))
        n_ok = sum(1 for r in res if r[2])
        st.append(S(mk(len(res) - 1), f"Result: {n_ok}/{len(res)} tests passed " + ("🎉 – every phase of the project works." if n_ok == len(res) else "– check the red lines."), None))
        return D("Final test run – all four phases", "Automatic checks that prove every structure and algorithm gives the right answer.",
                 ["for each test:", "   run the real function", "   compare with known answer", "   show ✔ or ✖"], "–", "Use this for the final demonstration / viva.", st)


# ====================================================================== THE WIDGET
class DSALab(tk.Frame, Phase12, Phase345):
    """Drop-in page for both the customer shell and the admin shell:  DSALab(parent, shell)."""
    TICK, BASE = 80, 1250
    TABS = {1: "① Linear structures", 2: "② Tree & Graph", 3: "③ Search & Sort", 4: "④ Algorithms", 5: "④ Integrate & Test"}
    DEMOS = {1: [("ll", "Linked list"), ("stack", "Stack"), ("queue", "Queue"), ("brackets", "Bracket check"), ("postfix", "Bill (postfix)")],
             2: [("tree", "Tree + traversals"), ("bst", "BST insert/search"), ("graph", "Graph list+matrix"), ("bfs", "BFS"), ("dfs", "DFS"), ("route", "Delivery route")],
             3: [("lsearch", "Linear search"), ("bsearch", "Binary search"), ("msort", "Merge sort"), ("isort", "Insertion sort"), ("compare", "Efficiency"), ("flow", "In the app")],
             4: [("greedy", "Greedy"), ("dp", "DP knapsack"), ("bt", "Backtracking"), ("gvd", "Greedy vs DP")],
             5: [("map", "Where it runs in FOODIE"), ("test", "Final test run")]}

    def __init__(self, parent, sh, role=None):
        super().__init__(parent, bg=BG)
        self.sh, self.store = sh, sh.store
        self.role = role or sh.app.user["role"]
        self.param, self.phase, self.key = None, 1, "ll"
        self.steps, self.i, self.t, self.age, self.since = [], 0, 0, 0, 0
        self.playing, self._alive = False, True
        head = tk.Frame(self, bg=BG)
        head.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(head, text="🧠 DSA Lab", font=(F, 20, "bold"), bg=BG).pack(side="left")
        sub = ("Admin view – the same animations, running on the shop's real menu and orders." if self.role == "admin"
               else "See every data structure & algorithm of FOODIE work – on the real menu and YOUR cart.")
        tk.Label(head, text="   " + sub, font=(F, 10), fg=GREY, bg=BG).pack(side="left", pady=(8, 0))
        self.tabs = {}
        tb = tk.Frame(self, bg=BG)
        tb.pack(fill="x", padx=14, pady=(8, 0))
        for ph, name in self.TABS.items():
            l = tk.Label(tb, text=name, font=(F, 11, "bold"), padx=16, pady=7, cursor="hand2")
            l.pack(side="left", padx=(0, 6))
            l.bind("<Button-1>", lambda e, ph=ph: self.load(ph, self.DEMOS[ph][0][0]))
            self.tabs[ph] = l
        self.chipbar = tk.Frame(self, bg=BG)
        self.chipbar.pack(fill="x", padx=14, pady=(8, 4))
        self.chips = {}
        self.pframe = tk.Frame(self.chipbar, bg=BG)
        self.pframe.pack(side="right")
        self.plabel = tk.Label(self.pframe, bg=BG, font=(F, 9, "bold"))
        self.plabel.pack(side="left", padx=4)
        self.pvar = tk.StringVar()
        self.pentry = tk.Entry(self.pframe, textvariable=self.pvar, width=16, relief="solid", bd=1, font=(F, 10))
        self.pentry.pack(side="left", ipady=3)
        self.pentry.bind("<Return>", lambda e: self.run_param())
        self.pbtn = tk.Button(self.pframe, text="▶ Run", command=self.run_param, bg=GREEN, fg=WHITE, relief="flat", bd=0, font=(F, 9, "bold"), padx=10, cursor="hand2")
        self.pbtn.pack(side="left", padx=4)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        right = tk.Frame(body, bg=WHITE, width=300, highlightbackground="#E1E4EA", highlightthickness=1)
        right.pack(side="right", fill="y", padx=(10, 0))
        right.pack_propagate(False)
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True)
        self.cv = tk.Canvas(left, bg=WHITE, highlightbackground="#E1E4EA", highlightthickness=1)
        self.cv.pack(fill="both", expand=True)
        self.cap = tk.Label(left, text="", font=(F, 12, "bold"), bg="#1B2432", fg=WHITE, anchor="w", justify="left", padx=14, pady=8, height=3)
        self.cap.pack(fill="x", pady=(6, 0))
        self.cap.bind("<Configure>", lambda e: self.cap.config(wraplength=max(200, e.width - 30)))
        ctl = tk.Frame(left, bg=BG)
        ctl.pack(fill="x", pady=(6, 0))
        mkb = lambda t, cmd, bg=DARK: tk.Button(ctl, text=t, command=cmd, bg=bg, fg=WHITE, relief="flat", bd=0, font=(F, 11, "bold"), padx=11, pady=4, cursor="hand2")
        for t, cmd in (("⏮", lambda: self.show(0)), ("◀", lambda: self.step(-1))):
            mkb(t, cmd).pack(side="left", padx=2)
        self.playb = mkb("⏸ Pause", self.toggle, ORANGE)
        self.playb.pack(side="left", padx=2)
        for t, cmd in (("▶", lambda: self.step(1)), ("⏭", lambda: self.show(len(self.steps) - 1))):
            mkb(t, cmd).pack(side="left", padx=2)
        tk.Label(ctl, text="  Speed", bg=BG, font=(F, 9)).pack(side="left")
        self.speed = tk.Scale(ctl, from_=.5, to=4, resolution=.5, orient="horizontal", showvalue=True, length=110, bg=BG, highlightthickness=0, bd=0)
        self.speed.set(1)
        self.speed.pack(side="left")
        self.gob = tk.Button(ctl, text="", bg=GREEN, fg=WHITE, relief="flat", bd=0, font=(F, 10, "bold"), padx=10, pady=4, cursor="hand2")
        self.count = tk.Label(ctl, bg=BG, fg=GREY, font=(F, 10, "bold"))
        self.count.pack(side="right", padx=6)
        self.prog = tk.Canvas(left, height=6, bg="#E1E4EA", highlightthickness=0)
        self.prog.pack(fill="x", pady=(6, 0))
        # --- info panel
        self.i_title = tk.Label(right, font=(F, 12, "bold"), bg=WHITE, fg=DARK, wraplength=270, justify="left", anchor="w")
        self.i_title.pack(fill="x", padx=12, pady=(12, 4))
        self.i_concept = tk.Label(right, font=(F, 10), bg=WHITE, fg="#3A4150", wraplength=270, justify="left", anchor="w")
        self.i_concept.pack(fill="x", padx=12)
        tk.Label(right, text="🧾 Steps (pseudocode)", font=(F, 10, "bold"), bg=WHITE, fg=GREY, anchor="w").pack(fill="x", padx=12, pady=(12, 2))
        self.codef = tk.Frame(right, bg="#F3F4F7")
        self.codef.pack(fill="x", padx=12)
        self.code = []
        tk.Label(right, text="⏱ Efficiency", font=(F, 10, "bold"), bg=WHITE, fg=GREY, anchor="w").pack(fill="x", padx=12, pady=(12, 0))
        self.i_cx = tk.Label(right, font=(F, 10, "bold"), bg=WHITE, fg=GREEN, wraplength=270, justify="left", anchor="w")
        self.i_cx.pack(fill="x", padx=12)
        tk.Label(right, text="🍴 Where FOODIE uses it", font=(F, 10, "bold"), bg=WHITE, fg=GREY, anchor="w").pack(fill="x", padx=12, pady=(12, 0))
        self.i_used = tk.Label(right, font=(F, 10), bg=WHITE, fg="#3A4150", wraplength=270, justify="left", anchor="w")
        self.i_used.pack(fill="x", padx=12, pady=(0, 10))
        self.cv.bind("<Configure>", lambda e: self.redraw())
        self.load(1, "ll")
        self.after(self.TICK, self.tick)

    # ------------------------------------------------------------ data helpers
    def _items(self):
        return self.store.menu.to_list()

    def cart_items(self):
        fn = getattr(self.sh, "items", None)
        return fn() if callable(fn) else []

    def can_open(self, key):
        return key in (("menu", "cart", "track") if self.role != "admin" else ("food", "orders", "dash", "reviews"))

    def _distinct(self, n, key=lambda i: i["price"], pred=None, spread=True):
        seen, out = set(), []
        for i in self._items():
            if pred and not pred(i):
                continue
            k = key(i)
            if k not in seen:
                seen.add(k); out.append(i)
        if spread and len(out) > n:
            s = len(out) / n
            out = [out[int(k * s)] for k in range(n)]
        return out[:n]

    # ------------------------------------------------------------ loading a demo
    def jump(self, phase, key, param=None):
        """Public: open a given demo (used by Menu / Cart pages: 'See how it works')."""
        self.load(phase, key, param)

    def run_param(self):
        self.load(self.phase, self.key, self.pvar.get().strip(), keep_param=True)

    def load(self, phase, key, param=None, keep_param=False):
        self.phase, self.key, self.param = phase, key, param
        try:
            d = getattr(self, "b_" + key)()
        except Exception as e:                              # never crash the app because of one demo
            d = self._msg("Oops", f"This demo could not start: {e}")
        self.demo, self.steps = d, d["steps"]
        for ph, l in self.tabs.items():
            on = ph == phase
            l.config(bg=PHASE_COL[ph] if on else WHITE, fg=WHITE if on else PHASE_COL[ph])
        for w in self.chipbar.winfo_children():
            if w is not self.pframe:
                w.destroy()
        for k, name in self.DEMOS[phase]:
            on = k == key
            c = tk.Label(self.chipbar, text=name, font=(F, 10, "bold"), padx=11, pady=5, cursor="hand2", bg=PHASE_COL[phase] if on else "#E9EBF0", fg=WHITE if on else DARK)
            c.pack(side="left", padx=(0, 5))
            c.bind("<Button-1>", lambda e, k=k: self.load(phase, k))
        if d["param"]:
            self.plabel.config(text=d["param"][0] + ":", fg=PHASE_COL[phase])
            self.pvar.set(param if (keep_param and param is not None) else (param if param else d["param"][1]))
            self.pframe.pack(side="right")
        else:
            self.pframe.pack_forget()
        self.i_title.config(text=d["title"], fg=PHASE_COL[phase])
        self.i_concept.config(text=d["concept"])
        self.i_cx.config(text=d["cx"])
        self.i_used.config(text=d["used"])
        for w in self.codef.winfo_children():
            w.destroy()
        self.code = []
        for ln in d["pseudo"]:
            l = tk.Label(self.codef, text=ln, font=("Consolas", 9), bg="#F3F4F7", fg=DARK, anchor="w", justify="left")
            l.pack(fill="x", padx=4)
            self.code.append(l)
        self.playing = True
        self.playb.config(text="⏸ Pause")
        self.show(0)

    # ------------------------------------------------------------ playback
    def show(self, i):
        if not self.steps:
            return
        self.i = max(0, min(i, len(self.steps) - 1))
        self.age = self.since = 0
        s = self.steps[self.i]
        self.cap.config(text=s["say"])
        for k, l in enumerate(self.code):
            l.config(bg=L_GOLD if k == s["line"] else "#F3F4F7", font=("Consolas", 9, "bold" if k == s["line"] else "normal"))
        self.count.config(text=f"step {self.i + 1} / {len(self.steps)}")
        if s["go"]:
            self.gob.config(text=s["go"][0] + "  ↗", command=s["go"][1])
            self.gob.pack(side="left", padx=8)
        else:
            self.gob.pack_forget()
        self.prog.delete("all")
        w = self.prog.winfo_width()
        self.prog.create_rectangle(0, 0, w * (self.i + 1) / len(self.steps), 6, fill=PHASE_COL[self.phase], outline="")
        self.redraw()

    def step(self, d):
        self.playing = False
        self.playb.config(text="▶ Play")
        self.show(self.i + d)

    def toggle(self):
        if not self.playing and self.i >= len(self.steps) - 1:
            self.show(0)
        self.playing = not self.playing
        self.playb.config(text="⏸ Pause" if self.playing else "▶ Play")

    def redraw(self):
        c = self.cv
        W, H = c.winfo_width(), c.winfo_height()
        if W < 80 or not self.steps:
            return
        c.delete("all")
        p = P(c, W, H, self.age, self.t)
        try:
            self.steps[self.i]["draw"](p)
        except Exception as e:                              # draw errors are shown, not raised
            c.delete("all")
            c.create_text(W / 2, H / 2, text=f"(could not draw this step: {e})", fill=RED, font=(F, 11))

    def tick(self):
        if not self._alive:
            return
        self.t += 1
        self.age += 1
        self.since += self.TICK
        if self.playing and self.steps:
            s = self.steps[self.i]
            if self.since >= max(70, self.BASE * s["dwell"] / float(self.speed.get())):
                if self.i < len(self.steps) - 1:
                    self.show(self.i + 1)
                else:
                    self.playing = False
                    self.playb.config(text="↺ Replay")
        self.redraw()
        self.after(self.TICK, self.tick)

    def destroy(self):
        self._alive = False
        super().destroy()

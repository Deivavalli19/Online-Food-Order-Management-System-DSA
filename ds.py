"""PHASE 1 & 2: Linear + hierarchical + graph data structures (built from scratch)."""


# ---------- PHASE 1: Linked list, Stack, Queue ----------
class Node:
    def __init__(self, data):
        self.data, self.next = data, None


class LinkedList:
    def __init__(self):
        self.head, self.size = None, 0

    def insert(self, data):                    # insert at end
        node = Node(data)
        if not self.head:
            self.head = node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = node
        self.size += 1

    def insert_front(self, data):
        node = Node(data)
        node.next, self.head = self.head, node
        self.size += 1

    def delete(self, pred):                    # delete first node matching pred
        prev, cur = None, self.head
        while cur:
            if pred(cur.data):
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                self.size -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def to_list(self):                         # traverse
        out, cur = [], self.head
        while cur:
            out.append(cur.data)
            cur = cur.next
        return out


class Stack:                                   # stack using linked list (top = head)
    def __init__(self):
        self.ll = LinkedList()

    def push(self, x):
        self.ll.insert_front(x)

    def pop(self):
        if self.is_empty():
            return None
        x = self.ll.head.data
        self.ll.head = self.ll.head.next
        self.ll.size -= 1
        return x

    def peek(self):
        return None if self.is_empty() else self.ll.head.data

    def is_empty(self):
        return self.ll.head is None

    def to_list(self):                         # bottom -> top
        return self.ll.to_list()[::-1]


class Queue:                                   # queue using linked list
    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def enqueue(self, x):
        node = Node(x)
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1

    def dequeue(self):
        if not self.head:
            return None
        x = self.head.data
        self.head = self.head.next
        if not self.head:
            self.tail = None
        self.size -= 1
        return x

    def to_list(self):
        out, cur = [], self.head
        while cur:
            out.append(cur.data)
            cur = cur.next
        return out


def check_brackets(expr):                      # stack: expression handling
    st, pairs = Stack(), {")": "(", "]": "[", "}": "{"}
    for ch in expr:
        if ch in "([{":
            st.push(ch)
        elif ch in pairs:
            if st.pop() != pairs[ch]:
                return False
    return st.is_empty()


def eval_postfix(expr):                        # e.g. "100 20 + 2 *" -> 240
    st = Stack()
    for tok in expr.split():
        if tok in "+-*/":
            b, a = st.pop(), st.pop()
            st.push({"+": a + b, "-": a - b, "*": a * b, "/": a / b}[tok])
        else:
            st.push(float(tok))
    return st.pop()


# ---------- PHASE 2: Binary tree, BST, Graph ----------
class TreeNode:
    def __init__(self, data):
        self.data, self.left, self.right = data, None, None


class BinaryTree:
    def __init__(self):
        self.root = None

    def insert_level(self, data):              # fills tree level by level
        node = TreeNode(data)
        if not self.root:
            self.root = node
            return
        q = Queue()
        q.enqueue(self.root)
        while q.size:
            cur = q.dequeue()
            if not cur.left:
                cur.left = node
                return
            if not cur.right:
                cur.right = node
                return
            q.enqueue(cur.left)
            q.enqueue(cur.right)

    def inorder(self, n="root"):
        n = self.root if n == "root" else n
        return [] if not n else self.inorder(n.left) + [n.data] + self.inorder(n.right)

    def preorder(self, n="root"):
        n = self.root if n == "root" else n
        return [] if not n else [n.data] + self.preorder(n.left) + self.preorder(n.right)

    def postorder(self, n="root"):
        n = self.root if n == "root" else n
        return [] if not n else self.postorder(n.left) + self.postorder(n.right) + [n.data]


class BST(BinaryTree):
    def __init__(self, key=lambda x: x):
        super().__init__()
        self.key = key

    def insert(self, data):
        node = TreeNode(data)
        if not self.root:
            self.root = node
            return
        cur = self.root
        while True:
            if self.key(data) < self.key(cur.data):
                if not cur.left:
                    cur.left = node
                    return
                cur = cur.left
            else:
                if not cur.right:
                    cur.right = node
                    return
                cur = cur.right

    def search(self, k):
        cur = self.root
        while cur:
            if k == self.key(cur.data):
                return cur.data
            cur = cur.left if k < self.key(cur.data) else cur.right
        return None


class Graph:                                   # adjacency list
    def __init__(self):
        self.adj = {}

    def add_edge(self, a, b):
        self.adj.setdefault(a, []).append(b)
        self.adj.setdefault(b, []).append(a)

    def bfs(self, start):
        seen, order, q = {start}, [], Queue()
        q.enqueue(start)
        while q.size:
            u = q.dequeue()
            order.append(u)
            for v in self.adj[u]:
                if v not in seen:
                    seen.add(v)
                    q.enqueue(v)
        return order

    def shortest_path(self, start, goal):
        """BFS that remembers each area's parent -> route with the FEWEST roads (list of areas), or None."""
        prev, q = {start: None}, Queue()
        q.enqueue(start)
        while q.size:
            u = q.dequeue()
            if u == goal:
                path = []
                while u is not None:
                    path.append(u)
                    u = prev[u]
                return path[::-1]
            for v in self.adj[u]:
                if v not in prev:
                    prev[v] = u
                    q.enqueue(v)
        return None

    def dfs(self, start, seen=None):
        seen = set() if seen is None else seen
        seen.add(start)
        order = [start]
        for v in self.adj[start]:
            if v not in seen:
                order += self.dfs(v, seen)
        return order

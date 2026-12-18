#!/usr/bin/env python3
"""Horonotace — periods of revolution computed from the tooth counts, as exact fractions.

Takes the arbors whose period the model states as known (inputs first), walks the meshes and
couplings and derives the period of every other arbor it can reach.  Planetary trains are
handled by Willis' rule: a mesh is judged in the frame of the arm (`hridel.unasec`), and
    absolute speed = speed relative to the arm + speed of the arm.

    python3 tools/periody.py examples/ukazka-planetova.yaml
    python3 tools/periody.py --check            # every example; only problems are listed

What it checks: a derived period against the stated `perioda`, every mesh that closes a loop,
and the links between files (`odkud`, `kam`, `ustroji.soubor`): the target must exist and an
input must turn as fast as the element it comes from.  Exit code 0 = no contradiction.

Limits: arbors that only rock (`pohyb: kyvavy`) and what hangs on them are not derived.  In a
bevel or worm mesh the tooth counts do not give the sense of rotation; unless the model states
it (`smysl`), the absolute period behind such a mesh has two possible values.
"""
import glob
import os
import re
import sys
from fractions import Fraction as F

if __package__:
    from .gear_counts import positive_count
    from .yaml_merge import load_model_file
else:
    if __name__ == "__main__":
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    from gear_counts import positive_count
    from yaml_merge import load_model_file

UNIT = {"s": F(1, 86400), "min": F(1, 1440), "h": F(1, 24), "d": F(1)}      # days
SENSE = {"po-smeru": 1, "proti-smeru": -1}
NEAR = F(1, 1000)                  # a stated period may be rounded: up to 0.1 % is not a contradiction


def period(text):
    """"1/2 d" -> 1/2; "8 min 34 s" -> 257/43200 (days); None when the text does not start with a number and a unit."""
    total, pos = F(0), 0
    part = re.compile(r"\s*(\d+(?:[.,]\d+)?)(?:\s*/\s*(\d+))?\s*(s|min|h|d)\b")
    while m := part.match(str(text or ""), pos):
        if m[2] and not int(m[2]):
            return None
        total, pos = total + F(m[1].replace(",", ".")) / int(m[2] or 1) * UNIT[m[3]], m.end()
    return total or None


def show(p):
    """Period in days -> text in a convenient unit, exact; a decimal value follows an unwieldy fraction."""
    unit = next((u for u in ("d", "h", "min") if p >= UNIT[u]), "s")
    if p >= F(1, 2) and (p / UNIT[unit]).denominator > 1:                    # 365/366 d, not 1460/61 h
        unit = "d"
    v = p / UNIT[unit]
    return f"{v} {unit}" + (f" (= {float(v):.6g})" if v.denominator > 1 else "")


class Solver:
    """speed[h] = (turns per day with sign, is the sense certain?)"""

    def __init__(self, doc, lang="en"):
        self.cs = lang == "cs"
        st = doc.get("stroj") or {}
        self.P = {p["id"]: p for p in st.get("prvky") or []}
        self.H = {h["id"]: h for h in st.get("hridele") or []}
        self.on = {e: h["id"] for h in self.H.values() for e in h.get("nese", [])}
        self.speed, self.problems = {}, []
        self.local = {}            # speeds relative to the parent, including unanchored trains
        self.seeds = {}            # given local speeds, including those with an unknown frame
        self.edges = []            # (arbor a, arbor b, ratio n_b/n_a in the frame of the arm, angled?, edge)
        self.sense_edges = []      # ordinary meshes constrain direction even without a tooth count
        for v in st.get("vazby") or []:
            z, d = v.get("z"), v.get("do")
            a, b = self.on.get(z), self.on.get(d)
            if not a or not b:
                continue
            if a == b:
                if v.get("typ") == "zaber":
                    message = ("obě kola záběru jsou na stejné hřídeli" if self.cs else
                               "meshing gears share the same arbor")
                    self.problems.append(f"{z} → {d}: {message} ({a})")
                continue
            if v.get("typ") == "zaber" and z in self.P and d in self.P:
                pair = (self.P[z], self.P[d])
                inner = any(p.get("ozubeni") == "vnitrni" or p.get("typ") == "venec" for p in pair)
                sign = 1 if inner else -1
                angled = bool(v.get("uhel")) or any(
                    p.get("ozubeni") in ("kuzelove", "snekove") or p.get("typ") == "sroub-bez-konce"
                    for p in pair)
                if not angled:
                    self.sense_edges.append((a, b, sign))
                za, zb = self.count(z), self.count(d)
                if za and zb:
                    self.edges.append((a, b, F(za, zb) * sign, angled, v))
            elif v.get("typ") == "spojka":
                self.sense_edges.append((a, b, 1))
                self.edges.append((a, b, F(1), False, v))
        for h in self.H:
            if self.depth(h) is None:
                self.problems.append(f"{h}: neznámý unášeč nebo cyklus mezi unášeči" if self.cs else
                                     f"{h}: `unasec` points to a missing arbor or in a circle")
        self.valid_topology = not self.problems
        if self.valid_topology:
            self.solve()

    def count(self, e):
        p = self.P.get(e, {})
        return positive_count(p.get("chody") if p.get("typ") == "sroub-bez-konce" else p.get("zuby"))

    def arm(self, h):
        return self.H[h].get("unasec")

    def depth(self, h):
        n = 0
        while self.arm(h):
            h, n = self.arm(h), n + 1
            if h not in self.H or n > len(self.H):
                return None
        return n

    def rocks(self, h):
        while h:
            if self.H[h].get("pohyb") == "kyvavy":
                return True
            h = self.arm(h)
        return False

    def frame(self, h):
        """Speed of the arm that carries arbor h; None when it is not known yet."""
        a = self.arm(h)
        return self.speed.get(a) if a else (F(0), True)

    def stated(self, h):
        """(speed relative to the arm, sense certain?) stated by the model itself."""
        if self.H[h].get("pohyb") == "pevny":
            return F(0), True
        p = period(self.H[h].get("perioda"))
        s = SENSE.get(self.H[h].get("smysl"))
        return (F(s or 1) / p, s is not None) if p else None

    def train_senses(self):
        """A stated direction constrains both sides of each ordinary mesh in its frame."""
        adjacent = {h: [] for h in self.H}
        for a, b, sign in self.sense_edges:
            if self.arm(a) != self.arm(b) or self.rocks(a) or self.rocks(b):
                continue
            adjacent[a].append((b, sign))
            adjacent[b].append((a, sign))

        # One reference per connected train. Compare every other stated sense
        # against it after solving, even when only a downstream wheel has a period.
        senses = {}
        for start in sorted(self.H):
            sense = SENSE.get(self.H[start].get("smysl"))
            if not sense or start in senses:
                continue
            senses[start] = sense
            stack = [start]
            while stack:
                h = stack.pop()
                for other, sign in adjacent[h]:
                    if other not in senses:
                        senses[other] = sign * senses[h]
                        stack.append(other)
        return senses

    def offset(self, h, carrier):
        """Speed of h's own frame relative to the frame of the mesh."""
        if self.arm(h) == carrier:
            return F(0), True   # cancels even if the carrier's speed is unknown
        own = self.frame(h)
        mesh = self.speed.get(carrier) if carrier else (F(0), True)
        if own is None or mesh is None:
            return None
        return own[0] - mesh[0], own[1] and mesh[1]

    def in_frame(self, h, carrier):
        local = self.relative(h)
        shift = self.offset(h, carrier)
        if local is None or shift is None:
            return None
        return local[0] + shift[0], local[1] and shift[1]

    def spread(self):
        go = True
        while go:
            go = False
            for h, (rel, certain) in self.local.items():
                frame = self.frame(h)
                if h not in self.speed and frame is not None:
                    self.speed[h] = (rel + frame[0], certain and frame[1])
                    go = True
            for a, b, ratio, angled, _ in self.edges:
                if self.rocks(a) or self.rocks(b):
                    continue
                carrier = self.arm(max((a, b), key=self.depth))
                for x, y, r in ((a, b, ratio), (b, a, 1 / ratio)):
                    if x not in self.local or y in self.local:
                        continue
                    source = self.in_frame(x, carrier)
                    shift = self.offset(y, carrier)
                    if source is None or shift is None:
                        continue
                    rel = source[0] * r - shift[0]
                    certain = source[1] and shift[1] and not angled
                    if not certain and y in self.senses and not shift[0]:
                        rel, certain = abs(rel) * self.senses[y], True
                    self.local[y] = (rel, certain)
                    go = True

    def solve(self):
        self.senses = self.train_senses()
        self.local.update({h: (F(0), True) for h in self.H if self.H[h].get("pohyb") == "pevny"})
        self.spread()
        # Prefer inputs, then shallower frames and driving wheels. Use stable
        # IDs to break ties between conflicting periods regardless of YAML order.
        inputs = {self.on[e] for e, p in self.P.items() if p.get("typ") == "vstup" and e in self.on}
        driven = {b for _, b, _, _, edge in self.edges if edge["typ"] == "zaber"}
        order = sorted(self.H, key=lambda h: (h not in inputs, self.depth(h), h in driven, h))
        pending = {}
        for h in order:
            if h not in self.local and not self.rocks(h):
                motion = self.stated(h)
                if motion is not None:
                    pending[h] = motion
        while pending:
            # Even without an absolute time base we can solve a whole local train.
            h = next((h for h in pending if self.frame(h) is not None), next(iter(pending)))
            self.seeds[h] = pending[h]
            rate = abs(pending[h][0]) * self.senses.get(h, 1)
            self.local[h] = (rate, h in self.senses or not self.arm(h))
            self.spread()
            pending = {h: value for h, value in pending.items() if h not in self.local}
        for a, b, ratio, angled, v in self.edges:
            if self.rocks(a) or self.rocks(b):
                continue
            carrier = self.arm(max((a, b), key=self.depth))
            left, right = self.in_frame(a, carrier), self.in_frame(b, carrier)
            if left is None or right is None:
                continue
            want, have = left[0] * ratio, right[0]
            sure = left[1] and right[1] and not angled
            if not near(abs(want), abs(have)) or (sure and want * have < 0):
                problem = ("záběr neodpovídá rychlostem hřídelí" if self.cs else
                           "the mesh contradicts the speeds of its arbors")
                self.problems.append(f"{v.get('z')} → {v.get('do')}: {problem}")
        for h in self.H:
            rel, st = self.relative(h), self.stated(h)
            if self.rocks(h):
                continue
            if rel and st and not near(abs(rel[0]), abs(st[0])):
                actual = text(abs(rel[0])) if rel[0] or self.cs else "fixed"
                given = self.H[h].get("perioda") or "pevny"
                self.problems.append(f"{h}: výpočet dává {actual}, v modelu je {given}" if self.cs else
                                     f"{h}: computed {actual}, the model states {given}")
            sense = SENSE.get(self.H[h].get("smysl"))
            direction = rel[0] if rel and rel[1] else self.senses.get(h)
            if sense and direction and direction * sense < 0:
                problem = "smysl otáčení neodpovídá údaji" if self.cs else "computed sense of rotation differs from"
                self.problems.append(f"{h}: {problem} `smysl: {self.H[h]['smysl']}`")

    def relative(self, h):
        return self.local.get(h)

    def absolute(self, h):
        """Possible absolute speeds: one value, two when the sense is open, none for a tilted axis on an arm."""
        rel = self.relative(h)
        if rel is None or h not in self.speed:
            return None
        if self.arm(h) and self.H[h].get("smer") == "rovnobezna" and rel[0]:
            return []
        frame, frame_known = self.frame(h)
        local, local_known = rel
        if not frame or not local or (frame_known and local_known):
            return [self.speed[h][0]]
        # A known local sense does not resolve an angled drive of the arm.
        # If both are open, simultaneous reversal preserves both periods.
        if local_known:
            return [local + abs(frame), local - abs(frame)]
        return [frame + abs(local), frame - abs(local)]


def near(a, b):
    return a == b or (a and b and abs(a - b) <= NEAR * max(a, b))


def text(n, sign=""):
    return "stojí" if n == 0 else sign + show(abs(1 / n))


def links(doc, path, *, cli=False):
    """[(where, {soubor, prvek} or {soubor}, element or None)] — references to other files, and problems."""
    st, base, bad = doc.get("stroj") or {}, os.path.dirname(os.path.abspath(path)), []
    refs = [(u["id"], {"soubor": u["soubor"]}, None) for u in st.get("ustroji") or [] if u.get("soubor")]
    refs += [(p["id"], p[k], p if k == "odkud" else None)
             for p in st.get("prvky") or [] for k in ("odkud", "kam") if p.get(k)]
    mine = Solver(doc)
    for who, ref, entry in refs:
        f = os.path.join(base, ref["soubor"])
        if not os.path.exists(f):
            bad.append(f"{who}: file {ref['soubor']} not found")
            continue
        if "prvek" not in ref:
            continue
        other = Solver(load_model_file(f, cli=cli))
        if ref["prvek"] not in other.P:
            bad.append(f"{who}: {ref['soubor']} has no element {ref['prvek']}")
            continue
        a, b = other.on.get(ref["prvek"]), mine.on.get(who)
        if entry and a in other.speed and b in mine.speed:
            source, target = other.absolute(a), mine.absolute(b)
            if source and target and not any(near(abs(x), abs(y)) for x in source for y in target):
                expected = " or ".join(text(abs(n)) for n in source)
                actual = " or ".join(text(abs(n)) for n in target)
                bad.append(f"{who}: turns in {actual}, but {ref['prvek']} in {ref['soubor']} turns in {expected}")
    return refs, bad


def report(path, *, cli=False):
    doc = load_model_file(path, cli=cli)
    s, rows = Solver(doc), []
    if not s.valid_topology:
        return s.problems + links(doc, path, cli=cli)[1]
    for h in s.H:
        rel, st = s.relative(h), s.stated(h)
        if rel is None:
            rows.append((h, s.arm(h) or "", "kývá" if s.rocks(h) else "–", "", ""))
            continue
        sign = lambda n, ok: "" if not n else ("+" if n > 0 else "−") if ok else "±"
        ab = s.absolute(h)
        # If both senses are open, reversing both preserves each period.
        signed = bool(ab) and (s.speed[h][1] or (len(ab) > 1 and (rel[1] or s.frame(h)[1])))
        note = "zadáno" if h in s.seeds else "souhlasí" if st and near(abs(rel[0]), abs(st[0])) else "NESOUHLASÍ" if st else ""
        rows.append((h, s.arm(h) or "", text(rel[0], sign(*rel)) if s.arm(h) else "",
                     "–" if ab is None else "nemá jednu hodnotu (šikmá osa)" if not ab else
                     " nebo ".join(text(n, sign(n, signed)) for n in ab), note))
    if not rows:
        print(f"# {os.path.basename(path)}: žádné hřídele (přehled ústrojí)")
        return s.problems + links(doc, path, cli=cli)[1]
    head = ("hřídel", "unášeč", "vůči ramenu", "absolutně", "model")
    w = [max(len(r[i]) for r in rows + [head]) for i in range(5)]
    print(f"# {os.path.basename(path)}   (+ po směru, − proti směru, ± smysl neznámý)")
    for r in [head] + rows:
        print("  " + "  ".join(c.ljust(w[i]) for i, c in enumerate(r)).rstrip())
    return s.problems + links(doc, path, cli=cli)[1]


def problems(path, *, cli=False):
    doc = load_model_file(path, cli=cli)
    return Solver(doc).problems + links(doc, path, cli=cli)[1]


def main(argv):
    files = [a for a in argv if not a.startswith("--")]
    if "--check" in argv and not files:
        files = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "*.yaml")))
    if not files:
        print(__doc__)
        return 0
    total = 0
    inspect_file = problems if "--check" in argv else report
    for f in files:
        bad = inspect_file(f, cli=True)
        total += len(bad)
        for b in bad:
            print(f"PROBLEM {os.path.basename(f)}: {b}")
    if "--check" in argv:
        print(f"periods and links: {total} problems ({len(files)} files)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

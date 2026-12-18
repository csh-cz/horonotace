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
    from .yaml_merge import load_model_file
else:
    if __name__ == "__main__":
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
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


def positive_count(value):
    """Match schema integers such as 96.0 without accepting booleans or rounding."""
    if type(value) is int or (type(value) is float and value.is_integer()):
        return int(value) if value > 0 else None
    return None


class Solver:
    """speed[h] = (turns per day with sign, is the sense certain?)"""

    def __init__(self, doc, lang="en"):
        self.cs = lang == "cs"
        st = doc.get("stroj") or {}
        self.P = {p["id"]: p for p in st.get("prvky") or []}
        self.H = {h["id"]: h for h in st.get("hridele") or []}
        self.on = {e: h["id"] for h in self.H.values() for e in h.get("nese", [])}
        self.speed, self.problems = {}, []
        self.seeds = {}            # given local speeds, including those with an unknown frame
        self.edges = []            # (arbor a, arbor b, ratio n_b/n_a in the frame of the arm, angled?, edge)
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
            if v.get("typ") == "zaber":
                za, zb = self.count(z), self.count(d)
                if za and zb:
                    pair = (self.P[z], self.P[d])
                    inner = any(p.get("ozubeni") == "vnitrni" or p.get("typ") == "venec" for p in pair)
                    angled = bool(v.get("uhel")) or any(
                        p.get("ozubeni") in ("kuzelove", "snekove") or p.get("typ") == "sroub-bez-konce"
                        for p in pair)
                    self.edges.append((a, b, F(za, zb) * (1 if inner else -1), angled, v))
            elif v.get("typ") == "spojka":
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

    def spread(self):
        go = True
        while go:
            go = False
            for h in self.H:                     # fixed arbors of an arm that is already known
                if h not in self.speed and self.H[h].get("pohyb") == "pevny" and self.frame(h):
                    self.speed[h] = self.frame(h)
                    go = True
            for a, b, ratio, angled, _ in self.edges:
                if self.rocks(a) or self.rocks(b):
                    continue
                for x, y, r in ((a, b, ratio), (b, a, 1 / ratio)):
                    if x not in self.speed or y in self.speed:
                        continue
                    f = self.frame(max((x, y), key=self.depth))      # the mesh lives on the deeper arm
                    if f is None:
                        continue
                    rel, ok = (self.speed[x][0] - f[0]) * r, self.speed[x][1] and f[1] and not angled
                    own = self.frame(y)
                    s = SENSE.get(self.H[y].get("smysl"))
                    if not ok and s and own == f:                    # a stated sense settles it
                        rel, ok = abs(rel) * s, True
                    self.speed[y] = (rel + f[0], ok)
                    go = True

    def solve(self):
        self.spread()
        # Revisit deferred inputs after each spread. A carrier may itself be
        # driven through a mesh, so YAML order is not a dependency order.
        inputs = {self.on[e] for e, p in self.P.items() if p.get("typ") == "vstup" and e in self.on}
        order = sorted(self.H, key=lambda h: (h not in inputs, self.depth(h)))
        pending = {}
        for h in order:
            if h not in self.speed and not self.rocks(h):
                motion = self.stated(h)
                if motion is not None:
                    pending[h] = motion
        while pending:
            h = next((h for h in pending if self.frame(h) is not None), None)
            if h is None:
                # The local period still measures turns even without an absolute speed.
                self.seeds.update(pending)
                break
            self.seeds[h] = pending[h]
            rel, certain = pending[h]
            # A fixed-frame seed can define the reference sense. On a moving
            # arm, adding or subtracting the relative speed changes the period.
            self.speed[h] = (rel + self.frame(h)[0], certain or not self.arm(h))
            self.spread()
            pending = {h: value for h, value in pending.items() if h not in self.speed}
        for a, b, ratio, angled, v in self.edges:                    # meshes that close a loop
            if a not in self.speed or b not in self.speed or self.rocks(a) or self.rocks(b):
                continue
            f = self.frame(max((a, b), key=self.depth))
            if f is None:
                continue
            want, have = (self.speed[a][0] - f[0]) * ratio, self.speed[b][0] - f[0]
            sure = self.speed[a][1] and self.speed[b][1] and f[1] and not angled
            if not near(abs(want), abs(have)) or (sure and want * have < 0):
                problem = ("záběr neodpovídá rychlostem hřídelí" if self.cs else
                           "the mesh contradicts the speeds of its arbors")
                self.problems.append(f"{v.get('z')} → {v.get('do')}: {problem}")
        for h in self.H:
            rel, st = self.relative(h), self.stated(h)
            if rel is None or st is None:
                continue
            if not near(abs(rel[0]), abs(st[0])):
                actual = text(abs(rel[0])) if rel[0] or self.cs else "fixed"
                given = self.H[h].get("perioda") or "pevny"
                self.problems.append(f"{h}: výpočet dává {actual}, v modelu je {given}" if self.cs else
                                     f"{h}: computed {actual}, the model states {given}")
            elif rel[1] and st[1] and rel[0] * st[0] < 0:
                problem = "smysl otáčení neodpovídá údaji" if self.cs else "computed sense of rotation differs from"
                self.problems.append(f"{h}: {problem} `smysl: {self.H[h]['smysl']}`")

    def relative(self, h):
        if h not in self.speed:
            return self.seeds.get(h)
        f = self.frame(h)
        if f is None:
            return None
        return self.speed[h][0] - f[0], self.speed[h][1] and f[1]

    def absolute(self, h):
        """Possible absolute speeds: one value, two when the sense is open, none for a tilted axis on an arm."""
        rel = self.relative(h)
        if rel is None or h not in self.speed:
            return None
        if self.arm(h) and self.H[h].get("smer") == "rovnobezna" and rel[0]:
            return []
        f = self.frame(h)[0]
        return [self.speed[h][0]] if rel[1] or not f or not rel[0] else [f + abs(rel[0]), f - abs(rel[0])]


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
            na, nb = abs(other.speed[a][0]), abs(mine.speed[b][0])
            if not near(na, nb):
                bad.append(f"{who}: turns in {text(nb)}, but {ref['prvek']} in {ref['soubor']} turns in {text(na)}")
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
        note = "zadáno" if h in s.seeds else "souhlasí" if st and near(abs(rel[0]), abs(st[0])) else "NESOUHLASÍ" if st else ""
        rows.append((h, s.arm(h) or "", text(rel[0], sign(*rel)) if s.arm(h) else "",
                     "–" if ab is None else "nemá jednu hodnotu (šikmá osa)" if not ab else
                     " nebo ".join(text(n, sign(n, len(ab) > 1 or rel[1])) for n in ab), note))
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

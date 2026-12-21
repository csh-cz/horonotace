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
it (`smysl`), the absolute period behind such a mesh can have multiple values.
"""
import glob
import os
import re
import sys
from fractions import Fraction as F
from operator import add, sub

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


# Each row pairs the directions chosen at ambiguous inputs with its signed rate.
# Only combine choices relevant to this shaft, never all trains in the document.
ZERO = [({}, F(0))]
MAX_VARIANTS = 4096  # bound the Cartesian product for deeply nested ambiguous arms


class TooManyVariants(Exception):
    pass


def joined(left, right):
    """Match shared choices before adding, subtracting or comparing two speeds."""
    common = left[0][0].keys() & right[0][0].keys()

    def key(choices):
        return tuple(choices[h] for h in common)

    index = {}
    for choices, value in right:
        index.setdefault(key(choices), []).append((choices, value))
    count = 0
    for choices, value in left:
        for other, second in index.get(key(choices), ()):
            count += 1
            if count > MAX_VARIANTS:
                raise TooManyVariants
            yield choices | other, value, second


def combine(left, right, operation):
    rows = [(choices, operation(a, b)) for choices, a, b in joined(left, right)]
    # An offset can cancel all dependence on the carrier.
    if all(value == rows[0][1] for _, value in rows):
        return [({}, rows[0][1])]
    return rows


def orient(h, rows, sense=None):
    """An input or angled mesh supplies a magnitude, not necessarily a direction."""
    magnitudes = [abs(n) for _, n in rows]
    if min(magnitudes) == max(magnitudes):
        rows = [({}, magnitudes[0])]
    if sense:
        return [(choices, abs(n) * sense) for choices, n in rows]
    if len(rows) * 2 > MAX_VARIANTS:
        raise TooManyVariants
    return [(choices | {h: sign}, abs(n) * sign) for choices, n in rows for sign in (1, -1)]


class DirectionChoices:
    """Independent sets of compatible direction assignments."""

    def __init__(self):
        self.constraints = []

    def require(self, checks):
        """Keep compatible choices across the train, including upstream carriers."""
        allowed = [(choices, True) for choices, ok in checks if ok]
        if not allowed:
            return False
        if len(allowed) == len(checks):
            return True
        # Restrictions on unrelated inputs remain separate.
        related = []
        for constraint in self.constraints:
            if allowed[0][0].keys() & constraint[0][0].keys():
                allowed = [(c, True) for c, _, _ in joined(allowed, constraint)]
                if not allowed:
                    return False
                related.append(constraint)
        for constraint in related:
            self.constraints.remove(constraint)
        self.constraints.append(allowed)
        return True

    def rates(self, rows):
        """Project the surviving solutions onto one arbor without losing signs."""
        for constraint in self.constraints:
            common = rows[0][0].keys() & constraint[0][0].keys()
            if common:
                allowed = {tuple(c[h] for h in common) for c, _ in constraint}
                rows = [(c, n) for c, n in rows if tuple(c[h] for h in common) in allowed]
        return list(dict.fromkeys(n for _, n in rows))


def motion_axes(parts, mounts, links):
    """Match elements to rotating bodies, separating loose parts from their supports."""
    loose = {e for e in mounts if parts.get(e, {}).get("ulozeni") == "volne"}
    axes = dict(mounts)
    if not loose:
        return axes

    # A coupling locks a loose wheel to a fixed neighbour during operation.
    # Only a chain on the same support can establish that attachment.
    # Couplings between supports constrain the two bodies later in the solver.
    neighbours = {}
    anchors = set(mounts) - loose
    for edge in links:
        if edge.get("typ") != "spojka":
            continue
        a, b = edge.get("z"), edge.get("do")
        if a not in mounts or b not in mounts:
            continue
        if mounts[a] == mounts[b]:
            neighbours.setdefault(a, []).append(b)
            neighbours.setdefault(b, []).append(a)
    pending = list(anchors)
    while pending:
        for other in neighbours.get(pending.pop(), ()):
            if other not in anchors:
                anchors.add(other)
                pending.append(other)

    # A free element can still mesh or drive another element. It shares the
    # bearing's frame and orientation, but not its period, direction or lock.
    for e in sorted(loose - anchors):
        axes[e] = "@" + e
    return axes


class Solver(DirectionChoices):
    """Keep local and absolute rates in the same consistent frames."""

    def __init__(self, doc, lang="en"):
        self.cs = lang == "cs"
        st = doc.get("stroj") or {}
        self.P = {p["id"]: p for p in st.get("prvky") or []}
        self.arbors = {h["id"]: h for h in st.get("hridele") or []}
        self.mounts = {e: h["id"] for h in self.arbors.values() for e in h.get("nese", [])}
        self.on = motion_axes(self.P, self.mounts, st.get("vazby") or [])
        self.H = dict(self.arbors)
        for e, axis in self.on.items():
            support = self.mounts[e]
            if axis != support:
                h = self.arbors[support]
                self.H[axis] = {key: h[key] for key in ("unasec", "smer") if key in h}
        self.speed, self.problems, self.problem_sources = {}, [], []
        super().__init__()
        self.local = {}            # speeds relative to the parent, including unanchored trains
        self.seeds = {}            # given local speeds, including those with an unknown frame
        self.edges = []            # (arbor a, arbor b, ratio n_b/n_a in the frame of the arm, angled?, edge)
        self.uncounted = []        # ordinary meshes with a known sign but no numeric ratio
        for v in st.get("vazby") or []:
            z, d = v.get("z"), v.get("do")
            a, b = self.on.get(z), self.on.get(d)
            if not a or not b:
                continue
            # Mesh geometry depends on the physical arbor even when one
            # wheel spins freely. Couplings instead operate on moving bodies.
            if v.get("typ") == "zaber" and self.mounts[z] == self.mounts[d]:
                message = ("obě kola záběru jsou na stejné hřídeli" if self.cs else
                           "meshing gears share the same arbor")
                self.problem(f"{z} → {d}: {message} ({self.mounts[z]})", v, "do")
                continue
            if a == b:
                continue
            if v.get("typ") == "zaber" and z in self.P and d in self.P:
                pair = (self.P[z], self.P[d])
                inner = any(p.get("ozubeni") == "vnitrni" or p.get("typ") == "venec" for p in pair)
                sign = 1 if inner else -1
                angled = bool(v.get("uhel")) or any(
                    p.get("ozubeni") in ("kuzelove", "snekove") or p.get("typ") == "sroub-bez-konce"
                    for p in pair)
                za, zb = self.count(z), self.count(d)
                if za and zb:
                    self.edges.append((a, b, F(za, zb) * sign, angled, v))
                elif not angled:
                    self.uncounted.append((a, b, sign))
            elif v.get("typ") == "spojka":
                self.edges.append((a, b, F(1), False, v))
        for h in self.H:
            if self.depth(h) is None:
                self.problem(f"{h}: neznámý unášeč nebo cyklus mezi unášeči" if self.cs else
                             f"{h}: missing carrier or cycle of carriers", self.H[h], "unasec")
        self.valid_topology = not self.problems
        if self.valid_topology:
            try:
                self.solve()
            except TooManyVariants:
                self.valid_topology = False
                self.speed.clear()
                self.local.clear()
                self.problem("Příliš mnoho kombinací směrů. Doplňte smysl otáčení." if self.cs else
                             "Too many direction combinations. Specify the sense of rotation.", st, "hridele")

    def problem(self, message, record, field):
        """Keep the original record for editors without changing CLI messages."""
        self.problems.append(message)
        self.problem_sources.append((record, field))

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
        return self.speed.get(a) if a else ZERO

    def stated(self, h):
        """Magnitude of the local speed stated by the model."""
        if self.H[h].get("pohyb") == "pevny":
            return F(0)
        p = period(self.H[h].get("perioda"))
        return 1 / p if p else None

    def train_senses(self, order):
        """A stated direction constrains both sides of each ordinary mesh in its frame."""
        adjacent = {h: [] for h in self.H}
        # A fixed-frame reference may be reversed freely only if it never
        # contributes to a moving frame or to a mesh across frames.
        moving = {self.arm(h) for h in self.H if self.arm(h)}
        incomplete = {h for a, b, _ in self.uncounted for h in (a, b)}
        meshes = [(a, b, None if angled else (1 if ratio > 0 else -1))
                  for a, b, ratio, angled, _ in self.edges]
        for a, b, sign in meshes + self.uncounted:
            if self.arm(a) != self.arm(b):
                moving.update((a, b))
                continue
            if not sign or self.rocks(a) or self.rocks(b):
                continue
            adjacent[a].append((b, sign))
            adjacent[b].append((a, sign))

        # Give each ordinary train a reference, preferring explicit senses.
        # Check closing edges too, even if a missing count rules out a ratio.
        senses, visited, conflicts = {}, {}, []
        rank = {h: i for i, h in enumerate(order)}
        references, partial = set(), []
        starts = sorted(self.H, key=lambda h: (self.H[h].get("smysl") not in SENSE, h))
        for start in starts:
            if start in visited:
                continue
            sense = SENSE.get(self.H[start].get("smysl"))
            visited[start] = sense or 1
            stack = [start]
            component, closing = [], None
            while stack:
                h = stack.pop()
                component.append(h)
                if sense:
                    senses[h] = visited[h]
                for other, sign in adjacent[h]:
                    expected = sign * visited[h]
                    if other not in visited:
                        visited[other] = expected
                        stack.append(other)
                    elif h < other and visited[other] != expected:
                        closing = (h, other)
            if closing:
                conflicts.append((component, closing))
                continue
            if incomplete.intersection(component):
                partial.append({h: visited[h] for h in component})
            if not sense and not self.arm(start) and moving.isdisjoint(component):
                # Preserve the CLI convention for an isolated train, once per
                # component even if missing counts require multiple inputs.
                inputs = [h for h in component if self.stated(h)]
                if inputs:
                    references.add(min(inputs, key=rank.get))
        return senses, conflicts, references, partial

    def in_frame(self, h, carrier):
        """Signed speed of h relative to the mesh carrier. None denotes the fixed frame."""
        if h == carrier:
            return ZERO
        if h and self.arm(h) == carrier:
            return self.local.get(h)

        def ancestry(arm):
            path = []
            while arm:
                path.append(arm)
                arm = self.arm(arm)
            return path

        # A shared outer motion cancels even when its speed is unknown.
        # Retain the signed choices on both paths below the common frame.
        own, mesh = ancestry(h), ancestry(carrier)
        while own and mesh and own[-1] == mesh[-1]:
            own.pop()
            mesh.pop()
        if any(arm not in self.local for arm in own + mesh):
            return None
        shift = ZERO
        for path, operation in ((own, add), (mesh, sub)):
            for arm in reversed(path):
                shift = combine(shift, self.local[arm], operation)
        return shift

    def spread(self):
        go = True
        while go:
            go = False
            for h, rel in self.local.items():
                frame = self.frame(h)
                if h not in self.speed and frame is not None:
                    self.speed[h] = combine(frame, rel, add)
                    go = True
            for a, b, ratio, angled, _ in self.edges:
                if self.rocks(a) or self.rocks(b):
                    continue
                carrier = self.arm(max((a, b), key=self.depth))
                for x, y, r in ((a, b, ratio), (b, a, 1 / ratio)):
                    if y in self.local:
                        continue
                    source = self.in_frame(x, carrier)
                    shift = self.in_frame(self.arm(y), carrier)
                    if source is None or shift is None:
                        continue
                    motion = [(choices, n * r) for choices, n in source]
                    if angled:
                        motion = orient(y, motion, self.senses.get(y) if shift == ZERO else None)
                    self.local[y] = combine(motion, shift, sub)
                    go = True

    def check_directions(self, a, b, left, right, sign):
        """A missing tooth count leaves the sign and joint standstill testable."""
        if not self.require([(c, x * y * sign > 0 or x == y == 0) for c, x, y in joined(left, right)]):
            problem = ("neslučitelný smysl otáčení" if self.cs else "incompatible sense of rotation")
            self.problem(f"{a} → {b}: {problem}", self.H[b], "smysl")

    def check_uncounted(self, partial, conflicts):
        # Express the outside wheel in the frame of the mesh. Its direction
        # constrains the whole local train even if the contact wheel has no
        # period. Never use a sign in place of a speed in a frame change.
        contacts = {}
        for a, b, sign in self.uncounted:
            if self.arm(a) == self.arm(b) or self.rocks(a) or self.rocks(b):
                continue
            if self.depth(a) < self.depth(b):
                a, b = b, a
            rates = self.in_frame(b, self.arm(a))
            if rates:
                contacts.setdefault(a, []).append((b, rates, sign))

        for group in partial:
            # Each observation carries its sign relative to the same reference.
            observations = []
            for h, parity in group.items():
                if h in self.local:
                    observations.append((h, self.local[h], parity))
                elif not observations and h in self.senses:
                    observations.append((h, [({}, self.senses[h])], parity))
            for h, parity in group.items():
                for other, rates, sign in contacts.get(h, ()):
                    observations.append((other, rates, parity * sign))
            if observations:
                a, left, reference = observations[0]
                for b, right, polarity in observations[1:]:
                    self.check_directions(a, b, left, right, reference * polarity)

        # A locked train also imposes standstill on its outside contacts.
        for component, _ in conflicts:
            for h in component:
                for other, rates, sign in contacts.get(h, ()):
                    self.check_directions(h, other, ZERO, rates, sign)

    def solve(self):
        # Prefer inputs, then shallower frames and driving wheels. Use stable
        # IDs to break ties between conflicting periods regardless of YAML order.
        inputs = {self.on[e] for e, p in self.P.items() if p.get("typ") == "vstup" and e in self.on}
        driven = {b for _, b, _, _, edge in self.edges if edge["typ"] == "zaber"}
        order = sorted(self.H, key=lambda h: (h not in inputs, self.depth(h), h in driven, h))
        self.senses, conflicts, references, partial = self.train_senses(order)
        self.local.update({h: ZERO for h in self.H if self.H[h].get("pohyb") == "pevny"})
        self.spread()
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
            sense = 1 if h in references else self.senses.get(h)
            self.local[h] = orient(h, [({}, pending[h])], sense)
            self.spread()
            pending = {h: value for h, value in pending.items() if h not in self.local}
        for a, b, ratio, angled, v in self.edges:
            if self.rocks(a) or self.rocks(b):
                continue
            carrier = self.arm(max((a, b), key=self.depth))
            left, right = self.in_frame(a, carrier), self.in_frame(b, carrier)
            if left is None or right is None:
                continue
            checks = [(c, near(abs(x * ratio), abs(y)) and (angled or x * ratio * y >= 0))
                      for c, x, y in joined(left, right)]
            if not self.require(checks):
                problem = ("záběr neodpovídá rychlostem hřídelí" if self.cs else
                           "the mesh contradicts the speeds of its arbors")
                self.problem(f"{v.get('z')} → {v.get('do')}: {problem}", v, "do")
        for h in self.H:
            if self.rocks(h):
                continue
            rel, st = self.local.get(h), self.stated(h)
            if rel and st is not None and not self.require([(c, near(abs(n), st)) for c, n in rel]):
                actual = " / ".join(text(abs(n)) if n or self.cs else "fixed" for n in self.local_rates(h))
                given = self.H[h].get("perioda") or ("pevný" if self.cs else "fixed")
                self.problem(f"{h}: výpočet dává {actual}, v modelu je {given}" if self.cs else
                             f"{h}: computed {actual}, the model states {given}", self.H[h],
                             "perioda" if "perioda" in self.H[h] else "pohyb")
            sense = SENSE.get(self.H[h].get("smysl"))
            if not sense:
                continue
            directions = rel or [({}, self.senses[h])]
            if not self.require([(c, n * sense >= 0) for c, n in directions]):
                direction = "clockwise" if sense > 0 else "counterclockwise"
                self.problem(f"{h}: smysl otáčení neodpovídá údaji `smysl: {self.H[h]['smysl']}`" if self.cs else
                             f"{h}: computed sense of rotation differs from {direction}", self.H[h], "smysl")

        self.check_uncounted(partial, conflicts)

        # A cycle that reverses its own direction can only be at rest.
        # Wait for motion supplied from outside, e.g. through a bevel mesh.
        for component, (a, b) in conflicts:
            driven = any(h in self.senses or self.stated(h) for h in component)
            if driven or not all(self.require([(c, n == 0) for c, n in self.local[h]])
                                 for h in component if h in self.local):
                problem = ("neslučitelné směry otáčení v uzavřeném soukolí" if self.cs else
                           "inconsistent directions in a closed train")
                self.problem(f"{a} → {b}: {problem}", self.H[b], "smysl")

    def relative(self, h):
        if h not in self.local:
            return None
        rates = self.rates(self.local[h])
        return rates[0], len(rates) == 1

    def local_rates(self, h):
        if h not in self.local:
            return []
        return list(dict.fromkeys(abs(n) for n in self.rates(self.local[h])))

    def absolute(self, h):
        """One representative per period, or none for a tilted axis on an arm."""
        if h not in self.speed:
            return None
        if self.arm(h) and self.H[h].get("smer") == "rovnobezna" and any(self.local_rates(h)):
            return []
        speeds = {}
        for n in self.rates(self.speed[h]):
            speeds.setdefault(abs(n), n)
        return list(speeds.values())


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
    # Each file may choose its directions independently, but all links to it
    # must agree on one solution. Scope the keys, including local constraints,
    # by the cached solver so equal arbor IDs in different files never collide.
    joint = DirectionChoices()
    models = {}
    multiple = sum(entry is not None for _, _, entry in refs) > 1

    def scoped(model, rows):
        return [({(model, h): sign for h, sign in choices.items()}, n) for choices, n in rows]

    def file_key(filename):
        # Follow symbolic links and recognize hard links and case aliases
        # without conflating distinct names on case-sensitive volumes.
        try:
            info = os.stat(filename)
        except OSError:
            return None
        return info.st_dev, info.st_ino

    def register(key, model):
        if key is not None:  # The current document may still be unsaved.
            models[key] = model
        joint.constraints.extend(scoped(model, rows) for rows in model.constraints)
        return model

    mine = register(file_key(path), Solver(doc))
    for who, ref, entry in refs:
        f = os.path.join(base, ref["soubor"])
        key = file_key(f)
        if key is None:
            bad.append(f"{who}: file {ref['soubor']} not found")
            continue
        if "prvek" not in ref:
            continue
        other = models.get(key)
        if other is None:
            other = register(key, Solver(load_model_file(f, cli=cli)))
        if ref["prvek"] not in other.P:
            bad.append(f"{who}: {ref['soubor']} has no element {ref['prvek']}")
            continue
        a, b = other.on.get(ref["prvek"]), mine.on.get(who)
        if entry and a in other.speed and b in mine.speed:
            source, target = other.absolute(a), mine.absolute(b)
            if not source or not target:
                continue
            if not any(near(abs(x), abs(y)) for x in source for y in target):
                expected = " or ".join(text(abs(n)) for n in source)
                actual = " or ".join(text(abs(n)) for n in target)
                bad.append(f"{who}: turns in {actual}, but {ref['prvek']} in {ref['soubor']} turns in {expected}")
                continue
            if (not multiple and other is not mine) or len(source) == len(target) == 1:
                continue
            left = scoped(other, other.speed[a]) if len(source) > 1 else [({}, source[0])]
            right = scoped(mine, mine.speed[b]) if len(target) > 1 else [({}, target[0])]
            try:
                if not joint.require([(c, near(abs(x), abs(y))) for c, x, y in joined(left, right)]):
                    bad.append(f"{who}: no common direction assignment satisfies the linked periods")
            except TooManyVariants:
                bad.append(f"{who}: too many linked direction combinations. Specify the sense of rotation.")
    return refs, bad


def report(path, *, cli=False):
    doc = load_model_file(path, cli=cli)
    s, rows = Solver(doc), []
    if not s.valid_topology:
        return s.problems + links(doc, path, cli=cli)[1]

    def motions(rates):
        signs = {}
        for n in rates:
            sign = "+" if n > 0 else "−"
            signs[abs(n)] = "±" if abs(n) in signs else sign
        return " nebo ".join(text(n, sign) for n, sign in signs.items())

    for h in s.arbors:
        if h not in s.local:
            rows.append((h, s.arm(h) or "", "kývá" if s.rocks(h) else "–", "", ""))
            continue
        rel, st = s.rates(s.local[h]), s.stated(h)
        ab = s.absolute(h)
        note = "zadáno" if h in s.seeds else ""
        if not note and st is not None:
            note = "souhlasí" if any(near(abs(n), st) for n in rel) else "NESOUHLASÍ"
        rows.append((h, s.arm(h) or "", motions(rel) if s.arm(h) else "",
                     "–" if ab is None else "nemá jednu hodnotu (šikmá osa)" if not ab else
                     motions(s.rates(s.speed[h])), note))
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

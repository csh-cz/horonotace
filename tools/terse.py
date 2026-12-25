#!/usr/bin/env python3
"""Horonotace — layer B (linear "terse" notation), draft B/0.1.

Layer B is a compact one-line string for a whole movement, meant for hand
writing, in-text citation and quick input.  It is a *lossy projection* of the
structural model (layer A): it keeps the topology, tooth counts and the key
qualifiers, and drops ids, notes, names, materials and positions.

    J: Zv>>Bu-96/12-90(>Ru=minuty)/12-80/10-Kk30, Ko, Kr:kotvovy, Ky{2 s}

    96/12      mesh (zaber), driver/driven — the classic train count
    -          same arbor (hridel)
    >> >       pohon / pohani          ~ ! #   tok / spousteni / blokuje
    +          spojka (coupling, 0.2 draft)
    ( ... )    branch                  ^1      cross reference (label)
    @1         concentric axis (osa)   {1 h}   period
    *1         arbor carried by the arm of ^1 (planetary train, 0.3 draft)
    {0} {~}    arbor that stands / only rocks; {+1 d} {-1 d} sense of rotation (0.3 draft)
    J: B: Z:   going / striking / chiming train; lowercase label = complication
    G: S: C:   English equivalents (--lang=en), e.g. G: W96/P12-Ew30-An

Grammar and rules: spec/vrstva-b.md.  This file is the reference canonicaliser.

Usage:
    python3 tools/terse.py examples/vezni-jici-bici.yaml      # A -> B
    python3 tools/terse.py --short examples/praga-orloj.yaml  # without roles/periods
    python3 tools/terse.py --parse 'J: 96/12-96/12-90/12-Kk30-Ko'   # B -> A (YAML)
    python3 tools/terse.py --canon '96/12 - 90/12-Kk30'       # B -> canonical B
    python3 tools/terse.py --all                              # every example
    python3 tools/terse.py --lang=en examples/en/vezni-jici-bici.yaml
    python3 tools/terse.py --lang=en --parse "G: 96/12-90/12-Ew30"
    python3 tools/terse.py --check                            # round-trip self-test
"""
import sys, os, re, json, glob
from collections import defaultdict
from typing import NoReturn

if __package__:
    from . import notation
    from .gear_counts import check_counts, with_integer_counts
else:
    if __name__ == "__main__":
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import notation
    from gear_counts import check_counts, with_integer_counts

VERSION = "B/0.1"

# ---------------------------------------------------------------- vocabulary

# typ -> two-letter symbol (capital + lowercase, like chemical elements).
# Any other typ is written as <slug>.  `kolo` and `pastorek` are special: K / P
# or a bare tooth count.
SYMBOLS = {
    # pohon
    "zavazi": "Zv", "buben": "Bu", "pero": "Pe", "perovnik": "Pv", "snek": "Sn",
    "retizek-snekovy": "Rs", "rohatka": "Ro", "zapadka": "Zp", "klika": "Kl",
    "natahovaci-ctyrhran": "Ct", "klicek": "Kc",
    # soukoli
    "cevkovy-pastorek": "Cp",
    # krok
    "krok": "Kr", "krokove-kolo": "Kk", "korunove-kolo": "Kn", "kolickove-kolo": "Ki",
    "cylindrove-kolo": "Cy", "kotva": "Ko", "kotva-grahamova": "Kg", "kotva-pakova": "Kp",
    "vreteno": "Vr", "paleta-kolikova": "Pk", "cylindr": "Cl", "detent": "De", "paleta": "Pa",
    # oscilator
    "kyvadlo": "Ky", "lihyr": "Li", "foliot": "Fo", "setrvacka": "Se", "vlasek": "Vl",
    # bici
    "zaverka": "Za", "pocitadlo": "Po", "pocetnik": "Pc", "stupnice": "St", "srdcovka": "Sd",
    "posuvka": "Ps", "vypousteci-kolo": "Vk", "vypousteci-paka": "Vp", "zaverna-paka": "Zr",
    "zapadka-pocetniku": "Zc", "sberaci-palec": "Sb", "vetrnik": "Ve", "kladivko": "Kd",
    "cimbal": "Ci", "zvon": "Zn",
    # ukazovaci
    "cifernik": "Cf", "rucka": "Ru", "soukoli-rucek": "Sr", "indikace": "In",
    # 0.3 (návrh): šroub bez konce (číslo = počet chodů), vstup, výstup, rameno, segment, vačka
    "sroub-bez-konce": "Sk", "vstup": "Vs", "vystup": "Vy", "rameno": "Ra", "segment": "Sg", "vacka": "Va",
}
SYM2TYP = {v: k for k, v in SYMBOLS.items()}
assert len(SYM2TYP) == len(SYMBOLS), "duplicate symbol"

# vazba.typ <-> operator, in canonical order
OPS = [("zaber", "/"), ("pohon", ">>"), ("pohani", ">"), ("tok", "~"),
       ("spousteni", "!"), ("blokuje", "#"), ("spojka", "+")]   # spojka: horonotace 0.2 (návrh)
OP_OF = dict(OPS)
TYP_OF_OP = {o: t for t, o in OPS}
OP_ORDER = {t: i for i, (t, _) in enumerate(OPS)}

DRIVE = {"zavazi", "buben", "pero", "perovnik", "snek", "zavitek", "retizek-snekovy",
         "rohatka", "zapadka", "klika", "natahovaci-ctyrhran", "klicek"}
ESC = {"krok", "krokove-kolo", "korunove-kolo", "kolickove-kolo", "cylindrove-kolo",
       "kotva", "kotva-grahamova", "kotva-pakova", "vreteno", "paleta-kolikova",
       "cylindr", "detent", "paleta", "paleta-vstupni", "paleta-vystupni"}
OSC = {"kyvadlo", "lihyr", "foliot", "setrvacka", "vlasek"}
IND = {"cifernik", "rucka", "soukoli-rucek", "indikace"}
GEAR = {"kolo", "pastorek", "cevkovy-pastorek", "krokove-kolo", "korunove-kolo",
        "kolickove-kolo", "cylindrove-kolo", "vypousteci-kolo", "venec"}
# a lone element of these types sits on an arbor of its own
ROTARY = GEAR | {"buben", "perovnik", "snek", "zavitek", "rohatka", "zaverka", "pocitadlo",
                 "stupnice", "srdcovka", "posuvka", "vetrnik", "vreteno", "kotva", "kotva-grahamova", "kotva-pakova",
                 "sroub-bez-konce", "vstup", "vystup", "rameno", "segment", "vacka", "paka", "kladka",
                 "hraci-valec"}
WORM = "sroub-bez-konce"           # its number is the number of starts (chody), not of teeth
NEW_03 = {"sroub-bez-konce", "vstup", "vystup", "rameno", "segment", "vacka", "paka", "kladka",
          "hraci-valec", "lano"}
SENSE = {"+": "po-smeru", "-": "proti-smeru"}
REST = {"0": "pevny", "~": "kyvavy"}

MAIN_OF = {"soukoli-jdouci": "J", "soukoli-bici": "B", "soukoli-zvonici": "Z"}
TYPE_OF_MAIN = {v: k for k, v in MAIN_OF.items()}
MAIN_ID = {"J": "jdouci", "B": "bici", "Z": "zvonici"}
SUBS = ("pohon", "krok", "oscilator", "ukazovaci")
# tok edges implied by the section structure (never written, always regenerated)
DEFAULT_TOK = {("pohon", None), (None, "krok"), ("krok", "oscilator"),
               (None, "oscilator"), (None, "ukazovaci")}

SLUG = r"[a-z0-9][a-z0-9-]*"
LABEL_PATTERN = r"(?:[{}]\d*|[a-z][a-z0-9-]*)"
MAIN_RE = re.compile(r"[JBZ]\d*\Z")
# bare value: a hyphen belongs to the value only when a lowercase letter follows,
# otherwise it is the same-arbor operator
BARE_RE = re.compile(r"\w+(?:-[a-z]\w*)*")
_PH = re.compile("\x01([DRA])(.*?)\x02")


def infer_pinion(n, partners):
    """A bare tooth count is a pinion iff it meshes and is the smaller member of
    every mesh it takes part in; otherwise it is a wheel."""
    return bool(partners) and all(p is not None and p > n for p in partners)


def _value(v):
    v = str(v)
    if BARE_RE.fullmatch(v):
        return v
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _is_main(label, kinds="JBZ"):
    return bool(MAIN_RE.match(label)) and label[0] in kinds


def _blockref(label, sub):
    return "&" + label + ("." + sub if sub else "")


# ================================================================ A -> B

class _Node:
    __slots__ = ("kind", "eid", "blk", "kids", "rest", "intra", "anchor")

    def __init__(self, kind, eid=None, blk=None):
        self.kind, self.eid, self.blk = kind, eid, blk
        self.kids, self.rest, self.intra, self.anchor = [], [], {}, False


class _Language:
    """Map tokens at grammar boundaries, never inside labels or literals."""
    def __init__(self, lang):
        if lang not in ("cs", "en"):
            raise ValueError(f"Unknown notation language {lang!r}")
        self.en = lang == "en"
        self.symbols = notation.SYMBOLS_EN if self.en else dict(SYMBOLS, kolo="K", pastorek="P")
        self.types = notation.inverse(self.symbols)
        self.trains = notation.TRAINS if self.en else {}
        self.sections_cs = notation.inverse(self.trains)
        self.labels_re = LABEL_PATTERN.format("".join(self.trains.values()) if self.en else "JBZ")
        self.subs = {notation.ASSEMBLIES[s] if self.en else s: s for s in SUBS}

    def word(self, obj, field, value, *, read=False):
        if not self.en:
            return value
        return notation.vocabulary_word(obj, field, value, english=not read)

    def label(self, label, *, read=False):
        names = self.sections_cs if read else self.trains
        return names.get(label[0], label[0]) + label[1:]

    def blockref(self, label, sub):
        return _blockref(self.label(label), self.word("ustroji", "typ", sub))


class _Canon:
    def __init__(self, doc, short=False, lang="cs"):
        self.language = _Language(lang)
        check_counts(doc or {}, lang)
        st = (doc or {}).get("stroj") or {}
        self.short = short
        self.warnings = []
        self.els = [with_integer_counts(p) for p in (st.get("prvky") or []) if isinstance(p, dict) and "id" in p]
        self.P = {p["id"]: p for p in self.els}
        self.idx = {p["id"]: i for i, p in enumerate(self.els)}
        self.blocks = [u for u in (st.get("ustroji") or []) if isinstance(u, dict) and "id" in u]
        self.H, self.members, self.shaft_of = {}, {}, {}
        for h in st.get("hridele") or []:
            self.H[h["id"]] = h
            self.members[h["id"]] = [e for e in h.get("nese", []) if e in self.P]
            for e in self.members[h["id"]]:
                self.shaft_of.setdefault(e, h["id"])
        self.vazby = st.get("vazby") or []
        self.konstrukce = (st.get("konstrukce") or {}).get("typ")
        self._map_blocks()
        self._collect_edges()
        self.visited, self.anchor, self.ref_targets = set(), {}, set()
        self._key = {}

    # ---- blocks -> sections ------------------------------------------------
    def _map_blocks(self):
        self.bref, labels, count = {}, [], defaultdict(int)
        for u in self.blocks:
            t = u.get("typ")
            if t in MAIN_OF:
                count[t] += 1
                lab = MAIN_OF[t] + (str(count[t]) if count[t] > 1 else "")
            elif t in SUBS:
                continue
            else:                                   # komplikace (or unknown type)
                lab = u["id"] if re.fullmatch(r"[a-z][a-z0-9-]*", u["id"]) else "k-" + u["id"]
            self.bref[u["id"]] = (lab, None)
            labels.append(lab)

        def first(kinds):
            return next((l for l in labels if _is_main(l, kinds)), None)

        def need_j():
            j = first("J")
            if j is None:
                labels.append("J")
                j = "J"
            return j

        def blk_of(x):                              # block id of an element / block
            if x in self.bref:
                return x
            p = self.P.get(x)
            return p.get("ustroji") if p else None

        order = {"pohon": 0, "krok": 1, "ukazovaci": 2, "oscilator": 3}
        for u in sorted((u for u in self.blocks if u.get("typ") in SUBS),
                        key=lambda u: order[u["typ"]]):
            t, bid, lab = u["typ"], u["id"], None
            mine = [p["id"] for p in self.els if p.get("ustroji") == bid]
            if t == "pohon":
                for v in self.vazby:                # edge out of the block or its elements
                    if v.get("z") == bid or v.get("z") in mine:
                        b = blk_of(v.get("do"))
                        if b in self.bref and b != bid and self.bref[b][1] is None:
                            lab = self.bref[b][0]
                            break
                if lab is None:                     # shared arbor
                    for e in mine:
                        for m in self.members.get(self.shaft_of.get(e), []):
                            b = self.P[m].get("ustroji")
                            if b in self.bref and self.bref[b][1] is None:
                                lab = self.bref[b][0]
                                break
                        if lab:
                            break
                lab = lab or first("J") or first("JBZ") or (labels[0] if labels else need_j())
                self.bref[bid] = (lab, "pohon" if _is_main(lab) else None)
            else:
                for v in self.vazby:
                    z = v.get("z")
                    if v.get("do") == bid and z in self.bref and _is_main(self.bref[z][0], "J"):
                        if t == "oscilator" or self.bref[z][1] is None:
                            lab = self.bref[z][0]
                            break
                self.bref[bid] = (lab or need_j(), t)

        def sec_key(l):
            if _is_main(l):
                return ("JBZ".index(l[0]), int(l[1:] or 1), "")
            return (3, 0, l)
        self.default_label = first("J") or (labels[0] if labels else None)
        if self.default_label is None and self.els:
            self.default_label = need_j()
        self.labels = sorted(dict.fromkeys(labels), key=sec_key)

    def section_of(self, e):
        b = self.P[e].get("ustroji")
        return self.bref[b][0] if b in self.bref else self.default_label

    # ---- vazby -> grouped edges ---------------------------------------------
    def _collect_edges(self):
        def node(x):
            if x in self.P:
                return ("el", x)
            if x in self.bref:
                return ("bl",) + self.bref[x]
            return None
        grouped = {}
        self.partners = defaultdict(list)
        for v in self.vazby:
            t, a, b = v.get("typ"), node(v.get("z")), node(v.get("do"))
            if t not in OP_OF or a is None or b is None:
                self.warnings.append(f"vazba skipped (unknown typ or endpoint): {v}")
                continue
            if a == b:
                continue
            if a[0] == "bl" and b[0] == "bl" and t == "tok" and a[1] == b[1] \
                    and (a[2], b[2]) in DEFAULT_TOK:
                continue
            if t == "zaber" and a[0] == b[0] == "el":
                self.partners[a[1]].append(self.P[b[1]].get("zuby"))
                self.partners[b[1]].append(self.P[a[1]].get("zuby"))
            grouped.setdefault((a, b), set()).add(t)
        self.out, self.inn, self.bout = defaultdict(list), defaultdict(list), defaultdict(list)
        for (a, b), ts in grouped.items():
            ops = "".join(OP_OF[t] for t in sorted(ts, key=lambda t: OP_ORDER[t]))
            if a[0] == "el":
                self.out[a[1]].append((b, ops))
                if b[0] == "el":
                    self.inn[b[1]].append(a[1])
            else:
                self.bout[a[1:]].append((b, ops))

    # ---- tokens ---------------------------------------------------------------
    def core(self, e):
        p = self.P[e]
        t, z = p.get("typ"), p.get("chody" if p.get("typ") == WORM else "zuby")
        z = z if isinstance(z, int) and not isinstance(z, bool) else None
        if t in ("kolo", "pastorek"):
            letter = self.language.symbols[t]
            if z is None:
                return letter
            inferred = "pastorek" if infer_pinion(z, self.partners.get(e, [])) else "kolo"
            return str(z) if inferred == t else letter + str(z)
        if t in SYMBOLS:
            sym = self.language.symbols[t]
        elif isinstance(t, str) and re.fullmatch(SLUG, t):
            sym = "<" + self.language.word("prvek", "typ", t) + ">"
        else:
            raise ValueError(f"prvek {e!r}: typ {t!r} is not a slug")
        return sym + (str(z) if z is not None else "")

    def key(self, e):
        """Static sort key: the token without labels, axis and arbor period."""
        if e not in self._key:
            p = self.P[e]
            s = self.core(e)
            if p.get("role") and not self.short:
                s += "." + _value(self.language.word("prvek", "role", p["role"]))
            if p.get("druh"):
                s += ":" + _value(self.language.word("prvek", "druh", p["druh"]))
            if p.get("ukazuje"):
                s += "=" + _value(p["ukazuje"])
            self._key[e] = s
        return self._key[e]

    def token(self, e, anchor):
        p, s = self.P[e], self.key(e)
        h = self.H.get(self.shaft_of.get(e)) if anchor else None
        per = None
        if p.get("typ") in OSC:
            per = p.get("perioda")
        elif h is not None and not self.short:
            per = h.get("perioda")
            rest = {v: k for k, v in REST.items()}.get(h.get("pohyb"))
            sign = {v: k for k, v in SENSE.items()}.get(h.get("smysl"), "")
            per = rest or (sign + str(per or "") if per or sign else None)
        if per:
            s += "{" + str(per).replace("\\", "\\\\").replace("}", "\\}") + "}"
        if h is not None and h.get("osa"):
            s += "\x01A" + str(h["osa"]) + "\x02"
        arm = self.members.get(h.get("unasec")) if h is not None else None
        if arm:                                      # the arm is named by an element of its arbor
            a = min(arm, key=lambda m: (self.rank(m), self.key(m), self.idx[m]))
            self.ref_targets.add(a)
            s += "*\x01R" + a + "\x02"
        return s + "\x01D" + e + "\x02"

    def rank(self, e):
        p = self.P[e]
        t = p.get("typ")
        if t in DRIVE or t == "vstup": return 0
        if t in ESC: return 2
        if t in OSC: return 3
        if t in IND: return 5
        if t in GEAR or p.get("zuby") is not None: return 1
        return 4

    # ---- spanning forest --------------------------------------------------------
    def _grp(self, e):
        h = self.shaft_of.get(e)
        return ("h", h) if h else ("e", e)

    def _enter(self, e, label, gm):
        mem = gm[self._grp(e)]
        self.visited.update(mem)
        E = _Node("el", e)
        h = self.shaft_of.get(e)
        if h:
            if h not in self.anchor:
                self.anchor[h] = e
                E.anchor = True
            else:                                    # arbor continues from another section
                self.ref_targets.add(self.anchor[h])
                E.kids.append(("-", _Node("ref", self.anchor[h])))
        nodes = {e: E}
        order = [e] + sorted((m for m in mem if m != e), key=lambda m: (self.key(m), self.idx[m]))
        for m in order[1:]:
            nodes[m] = _Node("el", m)
            E.rest.append(nodes[m])

        def okey(item):
            b, ops = item
            if b[0] == "el":
                return (0, self.key(b[1]), self.idx[b[1]], ops)
            return (1, _blockref(b[1], b[2]), 0, ops)
        for m in order:
            for b, ops in sorted(self.out[m], key=okey):
                if b[0] == "bl":
                    nodes[m].kids.append((ops, _Node("blk", blk=b[1:])))
                    continue
                x = b[1]
                if x in nodes:
                    E.intra[(m, x)] = ops
                elif x not in self.visited and self.section_of(x) == label:
                    nodes[m].kids.append((ops, self._enter(x, label, gm)))
                else:
                    self.ref_targets.add(x)
                    nodes[m].kids.append((ops, _Node("ref", x)))
        return E

    def _weight(self, n):
        if n.kind != "el":
            return 0
        return 1 + sum(self._weight(k) for _, k in n.kids) + sum(self._weight(r) for r in n.rest)

    def _own(self, n):
        return 1 + sum(self._weight(k) for _, k in n.kids)

    def _render(self, n):
        """-> (string with placeholders, weight, tie-break index)"""
        if n.kind == "ref":
            return "^\x01R" + n.eid + "\x02", 0, self.idx[n.eid]
        if n.kind == "blk":
            return self.language.blockref(*n.blk), 0, -1
        rest = sorted(n.rest, key=lambda r: (self._own(r), self.key(r.eid), self.idx[r.eid]))
        for r in rest:                               # keep `a->b` adjacent when possible
            if (n.eid, r.eid) in n.intra:
                rest.remove(r)
                rest.insert(0, r)
                break
        seq = [n] + rest
        intra = dict(n.intra)
        links = ["-" + intra.pop((a.eid, b.eid), "") for a, b in zip(seq, seq[1:])]
        by_id = {x.eid: x for x in seq}
        for (a, x), ops in intra.items():
            self.ref_targets.add(x)
            by_id[a].kids.append((ops, _Node("ref", x)))

        def rseq(i):
            cur, items = seq[i], []
            for ops, k in cur.kids:
                s, w, tb = self._render(k)
                # a reference sorts by the token it points to, not by its number
                sk = ops + "^" + self.key(k.eid) if k.kind == "ref" else _PH.sub("", ops + s)
                items.append((w, sk, tb, ops + s))
            if i + 1 < len(seq):
                s, w = rseq(i + 1)
                items.append((w, _PH.sub("", links[i] + s), self.idx[seq[i + 1].eid], links[i] + s))
            items.sort(key=lambda t: t[:3])
            out = self.token(cur.eid, i == 0 and n.anchor)
            out += "".join("(" + t[3] + ")" for t in items[:-1])
            if items:
                out += items[-1][3]
            return out, 1 + sum(t[0] for t in items)
        s, w = rseq(0)
        return s, w, self.idx[n.eid]

    def _section(self, label):
        elems = [p["id"] for p in self.els if self.section_of(p["id"]) == label]
        gm = defaultdict(list)
        for e in elems:
            gm[self._grp(e)].append(e)
        comps = []
        while True:
            cands = [g for g, mem in gm.items() if mem[0] not in self.visited]
            if not cands:
                break

            def indeg(g):
                return sum(1 for m in gm[g] for a in self.inn[m]
                           if a not in self.visited and self._grp(a) != g
                           and self.section_of(a) == label)

            def entry(g):
                mem = set(gm[g])
                return min(gm[g], key=lambda m: (any(a in mem for a in self.inn[m]),
                                                 self.rank(m), self.key(m), self.idx[m]))
            src = [g for g in cands if indeg(g) == 0] or cands
            e = min((entry(g) for g in src),
                    key=lambda m: (self.rank(m), self.key(m), self.idx[m]))
            comps.append(self._render(self._enter(e, label, gm))[0])
        for sub in (None,) + SUBS:                   # edges whose source is a block
            edges = self.bout.get((label, sub))
            if not edges:
                continue
            items = []
            for b, ops in edges:
                if b[0] == "el":
                    self.ref_targets.add(b[1])
                    s = ops + "^\x01R" + b[1] + "\x02"
                    items.append((self.key(b[1]), self.idx[b[1]], s))
                else:
                    items.append((_blockref(b[1], b[2]), -1, ops + self.language.blockref(b[1], b[2])))
            items.sort()
            comps.append(self.language.blockref(label, sub) + "".join("(" + t[2] + ")" for t in items[:-1])
                         + items[-1][2])
        return comps

    def run(self, lines=False):
        parts = []
        for label in self.labels:
            comps = self._section(label)
            parts.append(self.language.label(label) + ":" + (" " + ", ".join(comps) if comps else ""))
        s = (";\n" if lines else "; ").join(parts)
        labs, axes = {}, {}

        def repl(m):
            kind, k = m.group(1), m.group(2)
            if kind == "A":
                return "@%d" % axes.setdefault(k, len(axes) + 1)
            if kind == "D" and k not in self.ref_targets:
                return ""
            n = labs.setdefault(k, len(labs) + 1)
            return ("^%d" if kind == "D" else "%d") % n
        s = _PH.sub(repl, s)
        if self.konstrukce and not self.short:
            s = "[" + self.language.word("konstrukce", "typ", str(self.konstrukce)) + "]" + (" " + s if s else "")
        return s


def to_terse(doc, short=False, lines=False, lang="cs"):
    """Layer A document (dict) -> canonical layer B string."""
    return _Canon(notation.normalize(doc), short, lang).run(lines)


# ================================================================ B -> A

class ParseError(ValueError):
    pass


class _Parser:
    def __init__(self, text, lang="cs"):
        self.language = _Language(lang)
        self.s, self.i = text, 0
        self.elems, self.coax, self.edges = [], [], []
        self.sections, self.labels, self.konstrukce = [], {}, None
        self.cur = None

    def err(self, msg) -> NoReturn:
        raise ParseError(f"{msg} at position {self.i}: …{self.s[max(0, self.i - 12):self.i]}⟨here⟩"
                         f"{self.s[self.i:self.i + 12]}…")

    def ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def take(self, rx):
        m = re.compile(rx).match(self.s, self.i)
        if m:
            self.i = m.end()
        return m

    def expect(self, ch):
        self.ws()
        if self.peek() != ch:
            self.err(f"expected {ch!r}")
        self.i += 1

    # ---- grammar ----------------------------------------------------------------
    def record(self):
        self.ws()
        if self.peek() == "[":
            m = self.take(r"\[\s*(" + SLUG + r")\s*\]")
            # Reject foreign spellings before mapping to the internal Czech model.
            vocabulary = notation.CS_VALUES if self.language.en else notation.VALUES
            choices = vocabulary["konstrukce", "typ"]
            if not m or m.group(1) not in choices:
                expected = ", ".join(f"[{name}]" for name in choices)
                self.err(f"expected construction {expected}" if self.language.en
                         else f"očekávána konstrukce {expected}")
            self.konstrukce = choices[m.group(1)] if self.language.en else m.group(1)
        while True:
            self.ws()
            if not self.peek():
                break
            m = re.compile(r"(" + self.language.labels_re + r")\s*:").match(self.s, self.i)
            if m:
                self.i = m.end()
                self.cur = self.language.label(m.group(1), read=True)
            else:
                self.cur = "J"
            if self.cur not in self.sections:
                self.sections.append(self.cur)
            self.ws()
            while self.peek() and self.peek() != ";":
                self.chain()
                self.ws()
                if self.peek() == ",":
                    self.i += 1
                    self.ws()
                elif self.peek() and self.peek() != ";":
                    self.err("expected ',' or ';'")
            if self.peek() == ";":
                self.i += 1

    def chain(self):
        head = cur = self.node()
        while True:
            self.ws()
            if self.peek() == "(":
                self.i += 1
                ops = self.edge()
                if not ops:
                    self.err("expected an operator after '('")
                sub = self.chain()
                self.expect(")")
                self.link(cur, ops, sub)
            else:
                ops = self.edge()
                if not ops:
                    return head
                nxt = self.node()
                self.link(cur, ops, nxt)
                cur = nxt

    def edge(self):
        ops = []
        while True:
            self.ws()
            m = self.take(r">>|[>/~!#+-]")
            if not m:
                return ops
            ops.append(m.group(0))

    def link(self, a, ops, b):
        for op in ops:
            if op == "-":
                self.coax.append((a, b))
            else:
                self.edges.append((TYP_OF_OP[op], a, b))

    def value(self):
        if self.peek() == '"':
            self.i += 1
            out = []
            while True:
                c = self.peek()
                if not c:
                    self.err("unterminated string")
                self.i += 1
                if c == "\\" and self.peek():
                    out.append(self.peek())
                    self.i += 1
                elif c == '"':
                    return "".join(out)
                else:
                    out.append(c)
        m = self.take(BARE_RE.pattern)
        if not m:
            self.err("expected a value")
        return m.group(0)

    def node(self):
        self.ws()
        c = self.peek()
        if c == "^":
            m = self.take(r"\^(\d+)")
            if not m:
                self.err("expected a label number")
            return ("ref", int(m.group(1)))
        if c == "&":
            m = self.take(r"&(" + self.language.labels_re + r")(?:\.(" + "|".join(self.language.subs) + r"))?")
            if not m:
                self.err("expected a block reference")
            section = self.language.label(m.group(1), read=True)
            if section not in self.sections:
                self.sections.append(section)
            return ("blk", section, self.language.subs.get(m.group(2)))
        el = dict(kind=None, typ=None, zuby=None, section=self.cur)
        if c.isdigit():
            el["kind"] = "auto"
        elif c == "<":
            m = self.take(r"<(" + SLUG + r")>")
            if not m:
                self.err("expected <typ>")
            el["kind"], el["typ"] = "typ", self.language.word("prvek", "typ", m.group(1), read=True)
        elif c.isupper() and self.s[self.i + 1:self.i + 2].islower():
            sym = self.s[self.i:self.i + 2]
            if sym not in self.language.types:
                self.err(f"unknown symbol {sym!r}")
            self.i += 2
            el["kind"], el["typ"] = "typ", self.language.types[sym]
        elif c in self.language.types:
            self.i += 1
            el["kind"], el["typ"] = "typ", self.language.types[c]
        else:
            self.err("expected an element")
        m = self.take(r"\d+")
        if m:
            count = int(m.group(0))
            if count == 0:
                self.err("Tooth counts and worm starts must be positive" if self.language.en
                         else "Počet zubů a chodů musí být kladný")
            el["chody" if el["typ"] == WORM else "zuby"] = count
        idx = len(self.elems)
        self.elems.append(el)
        while True:
            c = self.peek()
            if c in (".", ":", "="):
                self.i += 1
                field = {".": "role", ":": "druh", "=": "ukazuje"}[c]
                value = self.value()
                el[field] = value if c == "=" else self.language.word("prvek", field, value, read=True)
            elif c == "{":
                self.i += 1
                out = []
                while True:
                    ch = self.peek()
                    if not ch:
                        self.err("unterminated {period}")
                    self.i += 1
                    if ch == "\\" and self.peek():
                        out.append(self.peek())
                        self.i += 1
                    elif ch == "}":
                        break
                    else:
                        out.append(ch)
                el["period"] = "".join(out).strip()
            elif c == "*":
                m = self.take(r"\*(\d+)")
                if not m:
                    self.err("expected the number of the arm")
                el["arm"] = int(m.group(1))
            elif c == "@":
                m = self.take(r"@(\d+)")
                if not m:
                    self.err("expected an axis number")
                el["axis"] = int(m.group(1))
            elif c == "^":
                m = self.take(r"\^(\d+)")
                if not m:
                    self.err("expected a label number")
                n = int(m.group(1))
                if n in self.labels:
                    self.err(f"label ^{n} defined twice")
                self.labels[n] = idx
            else:
                break
        return ("el", idx)

    # ---- model ----------------------------------------------------------------
    def model(self):
        self.record()
        E = self.elems

        def res(n):
            if n[0] == "ref":
                if n[1] not in self.labels:
                    raise ParseError(f"reference ^{n[1]} has no labelled element")
                return ("el", self.labels[n[1]])
            return n
        coax = [(res(a), res(b)) for a, b in self.coax]
        edges = [(t, res(a), res(b)) for t, a, b in self.edges]

        # wheel / pinion for bare tooth counts
        partners = defaultdict(list)
        for t, a, b in edges:
            if t == "zaber" and a[0] == b[0] == "el":
                partners[a[1]].append(E[b[1]]["zuby"])
                partners[b[1]].append(E[a[1]]["zuby"])
        for i, el in enumerate(E):
            if el["kind"] == "auto":
                el["typ"] = "pastorek" if infer_pinion(el["zuby"], partners[i]) else "kolo"

        # blocks
        used, blocks, block_id = set(), [], {}

        def uniq(base):
            name, n = base, 1
            while name in used:
                n += 1
                name = f"{base}-{n}"
            used.add(name)
            return name

        def block(label, sub):
            if not _is_main(label):
                sub = None
            elif sub != "pohon" and label[0] != "J":
                sub = None
            if (label, sub) not in block_id:
                if sub is None:
                    bid = MAIN_ID[label[0]] + ("-" + label[1:] if label[1:] else "") \
                        if _is_main(label) else label
                    typ = TYPE_OF_MAIN[label[0]] if _is_main(label) else "komplikace"
                elif sub == "pohon":
                    bid, typ = "pohon-" + label.lower(), "pohon"
                else:
                    bid, typ = sub + ("-" + label[1:] if label[1:] else ""), sub
                block_id[(label, sub)] = (uniq(bid), typ)
            return block_id[(label, sub)][0]

        def sub_of(typ):
            return ("pohon" if typ in DRIVE else "krok" if typ in ESC else
                    "oscilator" if typ in OSC else "ukazovaci" if typ in IND else None)
        for label in self.sections:
            block(label, None)
        for el in E:
            el["ustroji"] = block(el["section"], sub_of(el["typ"]))
        for t, a, b in edges:
            for n in (a, b):
                if n[0] == "blk":
                    block(n[1], n[2])

        def sec_key(l):
            return ("JBZ".index(l[0]), int(l[1:] or 1), "") if _is_main(l) else (3, 0, l)
        for label in sorted(self.sections, key=sec_key):
            for sub in ("pohon", None, "krok", "oscilator", "ukazovaci"):
                if (label, sub) in block_id:
                    bid, typ = block_id[(label, sub)]
                    blocks.append({"id": bid, "typ": typ})

        # elements
        counter, prvky = defaultdict(int), []
        for el in E:
            counter[el["typ"]] += 1
            el["id"] = uniq(f"{el['typ']}-{counter[el['typ']]}")
        for el in E:
            p = {"id": el["id"], "typ": el["typ"]}
            if el.get("role"): p["role"] = el["role"]
            if el.get("druh"): p["druh"] = el["druh"]
            p["ustroji"] = el["ustroji"]
            if el["zuby"] is not None: p["zuby"] = el["zuby"]
            if "chody" in el: p["chody"] = el["chody"]
            if el.get("ukazuje"): p["ukazuje"] = el["ukazuje"]
            if el.get("period") and el["typ"] in OSC: p["perioda"] = el["period"]
            prvky.append(p)

        # arbors
        parent = list(range(len(E)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for a, b in coax:
            if a[0] != "el" or b[0] != "el":
                raise ParseError("'-' (same arbor) needs two elements")
            ra, rb = find(a[1]), find(b[1])
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
        groups = defaultdict(list)
        for i in range(len(E)):
            groups[find(i)].append(i)
        hridele, arbor_at, arms = [], {}, {}
        for el in E:
            if "arm" in el and el["arm"] not in self.labels:
                raise ParseError(f"arm *{el['arm']} has no labelled element")
        carriers = {self.labels[el["arm"]] for el in E if "arm" in el}
        for root in sorted(groups):
            mem = groups[root]
            per = [E[i]["period"] for i in mem if E[i].get("period") and E[i]["typ"] not in OSC]
            axis = [E[i]["axis"] for i in mem if "axis" in E[i]]
            arm = {self.labels[E[i]["arm"]] for i in mem if "arm" in E[i]}
            if len(set(per)) > 1 or len(set(axis)) > 1 or len(arm) > 1:
                raise ParseError("one arbor carries two different periods, axes or arms")
            lone = E[mem[0]]
            if len(mem) == 1 and not per and not axis and not arm and mem[0] not in carriers \
                    and lone["typ"] not in ROTARY \
                    and lone["zuby"] is None:
                continue
            h = {"id": uniq(f"h-{len(hridele) + 1}")}
            if axis: h["osa"] = f"os-{axis[0]}"
            h["nese"] = [E[i]["id"] for i in mem]
            if per and per[0] in REST:
                h["pohyb"] = REST[per[0]]
            elif per:
                m = re.fullmatch(r"([+-]?)(.*)", per[0], re.S)
                if m[2]: h["perioda"] = m[2]
                if m[1]: h["smysl"] = SENSE[m[1]]
            arbor_at.update({i: h["id"] for i in mem})
            if arm: arms[h["id"]] = arm.pop()
            hridele.append(h)
        for h in hridele:
            if h["id"] in arms:
                h["unasec"] = arbor_at[arms[h["id"]]]

        # edges
        def ident(n):
            return E[n[1]]["id"] if n[0] == "el" else block(n[1], n[2])
        vazby, seen = [], set()
        for label in sorted(self.sections, key=sec_key):
            for a, b in (("pohon", None), (None, "krok"), ("krok", "oscilator"),
                         (None, "oscilator"), (None, "ukazovaci")):
                if (label, a) in block_id and (label, b) in block_id:
                    if (a, b) == (None, "oscilator") and (label, "krok") in block_id:
                        continue
                    v = ("tok", block_id[(label, a)][0], block_id[(label, b)][0])
                    seen.add(v)
                    vazby.append(dict(zip(("typ", "z", "do"), v)))
        for t, a, b in edges:
            v = (t, ident(a), ident(b))
            if v not in seen and v[1] != v[2]:
                seen.add(v)
                vazby.append(dict(zip(("typ", "z", "do"), v)))

        stroj = {}
        if self.konstrukce: stroj["konstrukce"] = {"typ": self.konstrukce}
        if blocks: stroj["ustroji"] = blocks
        if prvky: stroj["prvky"] = prvky
        if hridele: stroj["hridele"] = hridele
        if vazby: stroj["vazby"] = vazby
        new = any(p["typ"] in NEW_03 for p in prvky) or any(k in h for h in hridele for k in ("unasec", "pohyb", "smysl"))
        return {"horonotace": "0.3" if new else "0.1", "stroj": stroj}


def parse(text, lang="cs"):
    """Layer B string -> layer A document (dict).  Raises ParseError."""
    return _Parser(text, lang).model()


def canon(text, short=False, lines=False, lang="cs"):
    """Layer B string -> canonical layer B string."""
    return to_terse(parse(text, lang), short, lines, lang)


# ---------------------------------------------------------------- YAML output

_YAML_WORDS = {"true", "false", "null", "yes", "no", "on", "off", "y", "n"}


def _scalar(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_scalar(x) for x in v) + "]"
    s = str(v)
    if re.fullmatch(r"[a-z][a-z0-9-]*", s) and s not in _YAML_WORDS:
        return s
    return json.dumps(s, ensure_ascii=False)


def to_yaml(doc, comment=None, lang="cs"):
    """Layer A document -> YAML text in the style of examples/*.yaml."""
    def flow(d):
        return "{ " + ", ".join(f"{k}: {_scalar(v)}" for k, v in d.items()) + " }"
    out = []
    if comment:
        out += ["# " + line for line in comment.splitlines()]
    out.append(f'horonotace: "{doc.get("horonotace", "0.1")}"')
    movement, construction = ("movement", "construction") if lang == "en" else ("stroj", "konstrukce")
    st = (notation.english_model(doc) if lang == "en" else doc).get(movement) or {}
    if not st:
        out.append(movement + ": {}")
        return "\n".join(out) + "\n"
    out.append(movement + ":")
    if construction in st:
        out.append("  " + construction + ": " + flow(st[construction]))
    for field in ("ustroji", "prvky", "hridele", "vazby"):
        k = notation.FIELDS["stroj"][field] if lang == "en" else field
        if st.get(k):
            out.append(f"  {k}:")
            out += ["    - " + flow(d) for d in st[k]]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- CLI

def _signature(doc):
    """What layer B promises to keep: elements and typed edges, without ids."""
    st = doc.get("stroj") or {}
    P = {p["id"]: p for p in st.get("prvky") or []}
    shaft = {e: h["id"] for h in st.get("hridele") or [] for e in h.get("nese", [])}
    blk = {u["id"] for u in st.get("ustroji") or []}

    def el(p):
        return (p.get("typ"), p.get("zuby") or p.get("chody"), p.get("role"), p.get("druh"), p.get("ukazuje"))
    els = sorted(map(repr, (el(p) for p in P.values())))
    edges = sorted(repr((v.get("typ"), el(P[v["z"]]), el(P[v["do"]])))
                   for v in st.get("vazby") or []
                   if v.get("z") in P and v.get("do") in P)
    blocky = sum(1 for v in st.get("vazby") or []
                 if (v.get("z") in blk or v.get("do") in blk) and v.get("typ") != "tok")
    arbors = sorted(repr(sorted(map(repr, (el(P[e]) for e in h.get("nese", []) if e in P))))
                    for h in st.get("hridele") or [] if len(h.get("nese", [])) > 1)
    H = {h["id"]: h for h in st.get("hridele") or []}
    mem = lambda h: sorted(repr(el(P[e])) for e in h.get("nese", []) if e in P)
    arms = sorted(repr((mem(h), h.get("pohyb"), h.get("smysl"), mem(H[h["unasec"]]) if h.get("unasec") in H else None))
                  for h in H.values() if h.get("pohyb") or h.get("smysl") or h.get("unasec"))
    return els, edges, blocky, arbors, arms


def _read_model(path, *, cli=False):
    # Keep --parse and --canon usable without PyYAML.
    if __package__:
        from .yaml_merge import load_model_file
    else:
        from yaml_merge import load_model_file
    return load_model_file(path, cli=cli)


def _check(paths, lang="cs"):
    import yaml
    try:
        import jsonschema
        schema = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "..", "schema", "horonotace.schema.json")))
    except ImportError:
        jsonschema = schema = None
    bad = 0
    for path in paths:
        name, problems = os.path.basename(path), []
        try:
            doc = _read_model(path)
        except (ValueError, yaml.YAMLError, OSError) as error:
            print(f"FAIL {name}\n       {error}")
            bad += 1
            continue
        for short in (False, True):
            try:
                s = to_terse(doc, short, lang=lang)
                m = parse(s, lang)
            except ValueError as error:
                problems.append(str(error))
                break
            if to_terse(m, short, lang=lang) != s:
                problems.append(("short " if short else "") + "form is not a fixed point")
            if schema is not None:
                try:
                    jsonschema.validate(m, schema)
                except jsonschema.ValidationError as e:
                    problems.append("parsed model fails the schema: " + e.message)
            if not short:
                a, b = _signature(doc), _signature(m)
                for what, x, y in zip(("elements", "element edges", "block edges",
                                       "arbors", "arms and senses"), a, b):
                    if x != y:
                        problems.append(f"{what} differ after the round trip")
        print(("FAIL " if problems else "ok   ") + name + "".join("\n       " + p for p in problems))
        bad += bool(problems)
    if jsonschema is None:
        print("(jsonschema not installed — schema validation skipped)")
    return bad


def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    args = [a for a in argv if not a.startswith("--")]
    lang = next((flag[7:] for flag in flags if flag.startswith("--lang=")), "cs")
    if lang not in ("cs", "en"):
        print("Use --lang=cs or --lang=en", file=sys.stderr)
        return 2
    short, lines = "--short" in flags, "--lines" in flags
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    examples = sorted(glob.glob(os.path.join(root, "examples", "en" if lang == "en" else "", "*.yaml")))
    if "--help" in flags or (not args and not flags & {"--all", "--check"}):
        print(__doc__)
        return 0
    if "--check" in flags:
        return 1 if _check(args or examples, lang) else 0
    if "--parse" in flags or "--canon" in flags:
        text = sys.stdin.read() if args in ([], ["-"]) else " ".join(args)
        try:
            doc = parse(text, lang)
        except ParseError as e:
            print(("notation error: " if lang == "en" else "chyba zápisu: ") + str(e), file=sys.stderr)
            return 2
        if "--canon" in flags:
            print(to_terse(doc, short, lines, lang))
        else:
            print(to_yaml(doc, f"Generated from layer B ({VERSION}) by tools/terse.py\n"
                               + to_terse(doc, lang=lang), lang=lang), end="")
        return 0
    for path in (examples if "--all" in flags else args):
        try:
            c = _Canon(_read_model(path, cli=True), short, lang)
            s = c.run(lines or "--all" in flags)
        except ValueError as error:
            print(f"{path}: {error}", file=sys.stderr)
            return 1
        if "--all" in flags:
            print("# " + os.path.basename(path))
        print(s)
        for w in c.warnings:
            print("warning: " + w, file=sys.stderr)
        if "--all" in flags:
            print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

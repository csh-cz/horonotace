#!/usr/bin/env python3
"""Horonotace — vrstva C (vykreslení), v0.2.

Z horonotace YAML generuje schématickou „elevaci" soukolí ve stylu Oechslinových
tabulí / strojírenských kinematických schémat:

  * hřídel        = svislice mezi deskami (rám = obrys se stojkami),
  * soustředné    = jeden sloupec (Stützrohr), kola nad sebou,
    hřídele (osa)
  * kolo/pastorek = uzel na hřídeli s ⌐ závorkou a počtem zubů,
  * záběr         = stupňovité ortogonální spojení,
  * podsystém     = popisek se svorkou nad deskami,
  * krok/kyvadlo/závaží/indikace = vlastní značky.

Usage:  python3 tools/render_svg.py examples/praga-orloj.yaml render/praga-orloj.svg
        python3 tools/render_svg.py --all
"""
import sys, os, html, math, re
from collections import deque, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yaml_merge import load_model_file
from gear_counts import with_integer_counts
import i18n
import styly
from symboly import spiral   # spirála péra — stejný glyf jako v listu symbolů

LANG = "cs"

PAPER, INK, THIN = styly.PAPER, styly.INK, styly.THIN   # základní paleta (styl web)
HAIR = "#8d8473"
ACC = "#9a3b2e"      # spouštění / bití
DRV = "#705f31"      # pohon
OUT = "#33506b"      # indikace

GEARS = {"kolo", "pastorek", "krokove-kolo", "venec"}
OUTS  = {"rucka", "indikace"}
BICI  = {"zaverka", "rechen", "staffel", "vetrnik", "kladivko", "cimbal", "zvon"}
BICI_CS = {"zaverka": "závěrkové kolo", "pocitadlo": "počitadlo", "rechen": "početník",
           "staffel": "stupnice", "vetrnik": "větrník", "kladivko": "kladivo", "cimbal": "cimbál"}
DRIVE_T = {"zavazi", "pero", "perovnik"}
# 0.3 (návrh): součásti, které nejsou kola ani ukazatele — kreslí se vlastní značkou na své hřídeli
MECH_CS = {"sroub-bez-konce": "šroub bez konce", "vstup": "vstup", "vystup": "výstup", "rameno": "rameno",
           "vacka": "vačka", "paka": "páka", "segment": "segment", "kladka": "kladka",
           "hraci-valec": "hrací válec"}
MECH_EN = {"sroub-bez-konce": "worm", "vstup": "input", "vystup": "output", "rameno": "arm", "vacka": "cam",
           "paka": "lever", "segment": "sector", "kladka": "pulley", "hraci-valec": "pinned barrel"}
MECH_ROW = {"vacka", "paka", "kladka", "hraci-valec", "rameno"}


def T(cs, en):
    return en if LANG == "en" else cs


COLW, ROWH = 168, 64
TOP_PLATE, Y0 = 168, 232
TOP_PLATE0, Y00 = TOP_PLATE, Y0   # základní výšky; render() je podle potřeby posouvá dolů
DCY = 96                 # střed ciferníku nad deskou
DIAL_R = 17
MESH_FACTOR = 1.4        # hustota: rozteč sloupců = středová vzdálenost záběru × MESH_FACTOR
                         #   1,0 = přímý záběr (roztečné kružnice se dotýkají), >1 = volnější


def esc(s): return html.escape(str(s), quote=True)


def newer(doc):
    """Soubor s přírůstky 0.3 (návrh) — jen u něj smí nová pravidla měnit rozvržení."""
    return tuple(int(x) for x in str(doc.get("horonotace", "0.1")).split(".")) >= (0, 3)


def build(doc, own_rows=False):
    """Topologie a rozvržení. `own_rows`: každé samostatné soukolí dostane vlastní řady (jen 0.3)."""
    st = doc["stroj"]
    P = {p["id"]: with_integer_counts(p) for p in st.get("prvky", [])}
    hridele = st.get("hridele", [])
    vazby = st.get("vazby", [])
    ust_name = {u["id"]: u.get("nazev", u["id"]) for u in st.get("ustroji", [])}

    arbor_of, arbor_elems, osa_of = {}, {}, {}
    for h in hridele:
        arbor_elems[h["id"]] = list(h.get("nese", []))
        osa_of[h["id"]] = h.get("osa", h["id"])      # sloupec = osa nebo sama hřídel
        for e in h.get("nese", []):
            arbor_of[e] = h["id"]

    meshes = [(v["z"], v["do"]) for v in vazby
              if v.get("typ") == "zaber" and v.get("z") in P and v.get("do") in P]

    in_mesh = {e for zd in meshes for e in zd}
    col_key = {}                                 # prvek -> sloupec, když se liší od osy (viz dělení níže)
    def col_of(e):  return col_key.get(e) or osa_of.get(arbor_of.get(e), None)
    def is_gear(e):
        if e not in P: return False
        t = P[e].get("typ")
        if t == "rohatka": return False          # rohatka není kolo soukolí (kreslí ji natahování)
        if t == "sroub-bez-konce": return e in in_mesh    # má chody, ne zuby; v rozvržení zabírá místo jako kolo
        if t == "koliky" and e not in in_mesh: return False   # kolík, který nic nepohání záběrem
        return t in GEARS or "zuby" in P[e]

    # sloupce (osa) -> hřídele, a pořadí gear prvků ve sloupci
    col_arbors = defaultdict(list)
    for h in hridele:
        col_arbors[osa_of[h["id"]]].append(h["id"])

    # Hřídel, která prochází deskou: kola ústrojí `umisteni: cifernik` na ose, jež nese
    # i kola uvnitř rámu, dostanou vlastní sloupec „<osa>~cif" (kreslí se za rámem).
    ust_um = {u["id"]: u.get("umisteni", "ram") for u in st.get("ustroji", [])}
    def dial_side(e): return ust_um.get(P[e].get("ustroji")) == "cifernik"
    split_of = {}
    unasec = {h["id"]: h["unasec"] for h in hridele if h.get("unasec") in arbor_elems}
    shows = {v.get("z") for v in vazby if v.get("typ") == "pohani"}
    def placed(e):                               # co se kreslí na místě svého ústrojí (0.3: i vačka, páka, rameno…)
        return is_gear(e) or newer(doc) and e in P and (P[e].get("typ") in MECH_CS or e in shows)
    for c, arbs in list(col_arbors.items()):
        gs = [e for a in arbs for e in arbor_elems[a] if placed(e)]
        dial = [g for g in gs if dial_side(g)]
        if dial and len(dial) < len(gs):
            vc = f"{c}~cif"
            for g in dial: col_key[g] = vc
            col_arbors[vc] = [a for a in arbs if any(g in arbor_elems[a] for g in dial)
                              or any(any(e in P and dial_side(e) for e in arbor_elems[b]) for b, arm in unasec.items() if arm == a)]
            split_of[vc] = c

    col_gears = {}
    for c, arbs in col_arbors.items():
        g = []
        for a in arbs:
            g += [e for e in arbor_elems[a] if is_gear(e) and col_of(e) == c]
        col_gears[c] = g

    # --- root = kolo NA HŘÍDELI poháněné pohonem, jinak první kolo na hřídeli ---
    root = None
    for v in vazby:
        d = v.get("do")
        if v.get("typ") == "pohon" and is_gear(d) and arbor_of.get(d):
            root = d; break
    if root is None:                             # pohon přes spojku (šnek → hlavní kolo)
        for v in vazby:
            d = v.get("do")
            if v.get("typ") == "spojka" and is_gear(d) and arbor_of.get(d) \
                    and P.get(v.get("z"), {}).get("typ") in ("snek", "zavitek", "perovnik", "pero", "buben"):
                root = d; break
    if root is None:
        for h in hridele:
            gg = [e for e in h.get("nese", []) if is_gear(e)]
            if gg: root = gg[0]; break

    # --- řádky (svislá pozice) ---
    row = {}
    if root is not None:
        row[root] = 0
        q = deque([root]); seen = {root}
        while q:
            u = q.popleft()
            # poháněná kola (u je hnací); soustředná skupina se stohuje
            kids = [d for z, d in meshes if z == u and d not in row]
            grp = defaultdict(list)
            for d in kids: grp[col_of(d)].append(d)
            for _, mem in grp.items():
                for i, d in enumerate(mem):
                    row[d] = row[u] + i
                    if d not in seen: seen.add(d); q.append(d)
            # hnací kola (u je hnané)
            for z, d in meshes:
                if d == u and z not in row:
                    row[z] = row[u]
                    if z not in seen: seen.add(z); q.append(z)
            # souosost v rámci JEDNÉ hřídele
            a = arbor_of.get(u)
            if a:
                seq = [e for e in arbor_elems[a] if is_gear(e)]
                if u in seq:
                    iu = seq.index(u)
                    for j, g in enumerate(seq):
                        if g not in row:
                            row[g] = row[u] + (j - iu)
                            if g not in seen: seen.add(g); q.append(g)
        # další samostatná soukolí (0.3): každé se rozvine od svého prvního kola stejně jako první
        # a posune se níž, jen když by se krylo s už rozvrženým; starší soubory si drží rozvržení
        for g0 in ([g for gs in col_gears.values() for g in gs] if newer(doc) else []):
            if g0 in row or any(d == g0 and is_gear(z) for z, d in meshes): continue
            part = {g0: 0}; q = deque([g0])
            while q:
                u = q.popleft()
                seq = [e for e in arbor_elems.get(arbor_of.get(u), []) if is_gear(e)]
                near = [(d, part[u]) for z, d in meshes if z == u] + [(z, part[u]) for z, d in meshes if d == u]
                near += [(g, part[u] + seq.index(g) - seq.index(u)) for g in seq if u in seq]
                for g, r in near:
                    if g not in part and g not in row and is_gear(g): part[g] = r; q.append(g)
            taken = {(col_of(g), r) for g, r in row.items()}
            s = -min(part.values()) + (max(row.values(), default=-1) + 1 if own_rows else 0)
            while any((col_of(g), r + s) in taken for g, r in part.items()): s += 1
            for g, r in part.items(): row[g] = r + s
    # zbylá kola
    for c, gs in col_gears.items():
        base = max([row.get(g, -1) for g in gs] + [-1]) + 1
        k = 0
        for g in gs:
            if g not in row: row[g] = base + k; k += 1
    # dvě kola téhož sloupce ve stejném řádku (soustředné trubky) → druhé posuň na volný řádek
    for c, gs in col_gears.items():
        used = set()
        for g in gs:
            r = row[g]
            while r in used: r += 1
            row[g] = r; used.add(r)
    # A compound train can return to a separate sleeve on the driving
    # axis. Keep the two ends of each independent mesh in one plane.
    drivers = defaultdict(set)
    for z, d in meshes:
        drivers[col_of(z)].add(arbor_of.get(z))
    stacked = (newer(doc) and not split_of and sum(len(a) > 1 for a in col_arbors.values()) >= 2
               and len(in_mesh) == 2 * len(meshes) and in_mesh <= row.keys()
               and any(P[e].get("roztecny_prumer") for e in in_mesh)
               and any(drivers[col_of(d)] - {arbor_of.get(d)} for _, d in meshes))
    if stacked:
        for i, (z, d) in enumerate(meshes):
            row[z] = row[d] = i
        for g in row.keys() - in_mesh:
            row[g] += len(meshes)
    # součásti 0.3 (vačka, páka…) mají ve sloupci vlastní řádek; člen poháněný přes `pohani` stojí
    # ve stejném řádku jako to, co ho pohání, když je tam volno
    mech = [e for seq in arbor_elems.values() for e in seq if e in P and P[e].get("typ") in MECH_ROW and e not in row]
    used = defaultdict(set)
    for g, r in row.items(): used[col_of(g)].add(r)
    for e in mech:
        src = next((v.get("z") for v in vazby if v.get("typ") == "pohani" and v.get("do") == e), None)
        base = max([row[g] for g in arbor_elems[arbor_of[e]] if g in row] + [-1]) + 1
        r = row[src] if src in row else base
        while r in used[col_of(e)]: r += 1
        row[e] = r; used[col_of(e)].add(r)
    # ne-kola na hřídeli (kotva, šnek…) dědí řádek sousedního kola (ne pluje na 0)
    for a, seq in arbor_elems.items():
        last = None
        for e in seq:
            if e in row: last = row[e]
            elif last is not None: row[e] = last
        nxt = None
        for e in reversed(seq):
            if e in row: nxt = row[e]
            elif nxt is not None: row[e] = nxt

    # --- pořadí sloupců (x) = BFS přes sousednost danou záběry ---
    cadj = defaultdict(set)
    for z, d in meshes:
        cz, cd = col_of(z), col_of(d)
        if cz and cd and cz != cd: cadj[cz].add(cd); cadj[cd].add(cz)
    links = []                                   # sousednost mimo záběry (drží sloupce u sebe)
    for vc, c in split_of.items():               # obě části téže hřídele spolu sousedí
        links.append((c, vc))
    esc_cols = [c for c, gs in col_gears.items()
                if any(P[g].get("typ") in ("krokove-kolo", "korunove-kolo") for g in gs)]
    for c, arbs in col_arbors.items():           # hřídel vřetene (bez kol) patří ke korunovému kolu
        if (not col_gears[c] and esc_cols and c not in esc_cols
                and any(P.get(e, {}).get("typ") == "vreteno" for a in arbs for e in arbor_elems[a])):
            links.append((esc_cols[-1], c))
        for e in (e for a in arbs for e in arbor_elems[a] if P.get(e, {}).get("typ") == "kotva"):
            if not col_gears[c] and esc_cols and c not in esc_cols:      # kotva na vlastní hřídeli: u krokového kola
                links.append((esc_cols[-1], c))
                row[e] = next(row[g] for g in col_gears[esc_cols[-1]] if P[g].get("typ") in ("krokove-kolo", "korunove-kolo"))
    for a, b in links:
        cadj[a].add(b); cadj[b].add(a)
    rootcol = col_of(root) if root else None
    corder, cs = [], set()
    def cbfs(s):
        qq = deque([s])
        while qq:
            c = qq.popleft()
            if c in cs: continue
            cs.add(c); corder.append(c)
            for b in sorted(cadj[c], key=lambda k: str(k)):
                if b not in cs: qq.append(b)
    if rootcol: cbfs(rootcol)
    for c in col_gears:
        if c not in cs: cbfs(c)

    # pořadí: nejdřív sloupce v rámu, potom sloupce na straně ciferníku — stabilně,
    # jinak pořadí z BFS zůstává
    def col_rank(c):
        bs = [P[g].get("ustroji") for g in col_gears[c] if P[g].get("ustroji")]
        return 1 if any(ust_um.get(b) == "cifernik" for b in bs) else 0
    corder = sorted(corder, key=col_rank)

    # Když by spoj záběru vedl přes kolo cizího sloupce, srovnají se sloupce uvnitř skupiny
    # (rám / strana ciferníku) tak, aby se to nestalo a spoje byly co nejkratší.
    # Pořadí bez takové kolize zůstává, jak ho dalo BFS.
    corder0 = list(corder)                       # pořadí z BFS (vrstva E ho používá beze změny)
    if True:
        import itertools
        idx0 = {c: i for i, c in enumerate(corder)}
        def cost(order):
            pos = {c: i for i, c in enumerate(order)}
            conf = span = 0
            for z, d in meshes:
                cz, cd = col_of(z), col_of(d)
                if cz == cd or cz not in pos or cd not in pos: continue
                lo, hi = sorted((pos[cz], pos[cd])); span += hi - lo
                for c in order[lo + 1:hi]:
                    if any(row.get(g) in (row.get(z), row.get(d)) for g in col_gears[c]): conf += 1
            for a, b in links:
                if a in pos and b in pos: span += abs(pos[a] - pos[b])
            return (conf, span, [idx0[c] for c in order])
        for rank in (0, 1):
            if cost(corder)[0] == 0: break
            grp = [c for c in corder if col_rank(c) == rank]
            first = [c for c in grp if c == rootcol or c in split_of][:1]
            rest = [c for c in grp if c not in first]
            if not 2 <= len(rest) <= 7: continue
            def full(perm):
                g2 = first + list(perm)
                it = iter(g2)
                return [next(it) if col_rank(c) == rank else c for c in corder]
            corder = min((full(pm) for pm in itertools.permutations(rest)), key=cost)

    # 0.3: hřídele na rameni stojí pohromadě vedle osy, se kterou se rameno otáčí, ostatní mimo ně
    def carried(a):                              # sloupce hřídelí na rameni `a`, i přes další rameno
        def on(h, n=0): return h in unasec and n < len(unasec) and (unasec[h] == a or on(unasec[h], n + 1))
        return {c for c in corder if col_arbors[c] and all(on(h) for h in col_arbors[c])}
    if newer(doc):
        for a in dict.fromkeys(unasec.values()):
            for rank in (0, 1):
                A = [c for c in corder if c in carried(a) and col_rank(c) == rank]
                ca = next((c for c in corder if a in col_arbors[c] and col_rank(c) == rank), None)
                if not A or ca is None: continue
                near, todo = [], [ca]            # soukolí, které zabírá s osou ramene mimo rameno: nalevo od ní
                while todo:
                    for b in sorted(cadj[todo.pop(0)], key=str):
                        if b not in near and b != ca and b not in A and b in corder and col_rank(b) == rank:
                            near.append(b); todo.append(b)
                rest = [c for c in corder if c not in A]
                right = set(rest[rest.index(ca) + 1:])
                mv = [c for c in near if c in right]
                i = rest.index(ca)
                corder = rest[:i] + mv[::-1] + [ca] + A + [c for c in rest[i + 1:] if c not in mv]

    if stacked and rootcol:
        # Unfold the longer drive branch to the left of the driving shaft.
        frame = [c for c in corder if not col_rank(c)]
        output = [c for c in frame if c != rootcol and len(col_arbors[c]) > 1]
        left = [c for c in frame if c != rootcol and c not in output]
        left.sort(key=lambda c: min((row[g] for g in col_gears[c]), default=0))
        corder = left[::-1] + [rootcol] + output + [c for c in corder if col_rank(c)]

    # Vložený pastorek stojí mezi koly, která spojuje: hřídele na témže rameni si prohodí místa,
    # jen když tím ubude spojů vedených přes cizí kolo.
    if newer(doc):
        for a in dict.fromkeys(unasec.values()):
            at = [i for i, c in enumerate(corder) if c in carried(a)]
            if not 2 <= len(at) <= 6 or not cost(corder)[0]: continue
            def swapped(perm):
                order = list(corder)
                for i, c in zip(at, perm): order[i] = c
                return order
            best = min((swapped(pm) for pm in itertools.permutations([corder[i] for i in at])
                        if [col_rank(c) for c in pm] == [col_rank(corder[i]) for i in at]), key=cost)
            if cost(best)[0] < cost(corder)[0]: corder = best

    crossed = 0                                  # spoje záběru, které vedou přes cizí kolo nebo součást
    pos = {c: i for i, c in enumerate(corder)}
    for z, d in meshes:
        cz, cd = col_of(z), col_of(d)
        if cz == cd or cz not in pos or cd not in pos: continue
        lo, hi = sorted((pos[cz], pos[cd]))
        for c in corder[lo + 1:hi]:
            crossed += any(col_of(g) == c and row[g] in (row.get(z), row.get(d)) for g in row
                           if is_gear(g) or P[g].get("typ") in MECH_ROW)
    if newer(doc) and crossed and not own_rows:  # řadu sdílejí soukolí, jen když se jejich čáry nekříží s cizím kolem
        alt = build(doc, own_rows=True)
        if alt["crossed"] < crossed: return alt

    return dict(stacked=stacked, doc=doc, P=P, vazby=vazby, meshes=meshes, ust_name=ust_name, crossed=crossed, carried=carried,
                arbor_of=arbor_of, arbor_elems=arbor_elems, col_of=col_of,
                col_arbors=col_arbors, col_gears=col_gears, corder=corder,
                row=row, is_gear=is_gear, split_of=split_of, corder0=corder0)


def render(B, regions=None, links=None):
    def target(ident, x, y, rx, ry, angle=0):
        if links is not None and ident:
            links.append(dict(id=ident, x=x, y=y, rx=rx, ry=ry, angle=angle))

    P, row, vazby = B["P"], B["row"], B["vazby"]
    corder, col_gears, col_arbors = B["corder"], B["col_gears"], B["col_arbors"]
    split_of = B.get("split_of", {})
    dial_u = {u["id"] for u in B["doc"]["stroj"].get("ustroji", []) if u.get("umisteni") == "cifernik"}
    dial_el = {e for e, p in P.items() if p.get("ustroji") in dial_u}
    def geo_arbors(c):                           # hřídele, které ve sloupci nesou kola (jinak všechny)
        g = [a for a in col_arbors[c]
             if any(B["is_gear"](e) and B["col_of"](e) == c or P.get(e, {}).get("typ") in MECH_CS and B["col_of"](e) == c
                    or newer(B["doc"]) and B["col_of"](e) == c and any(
                        v.get("typ") == "pohani" and v.get("z") == e for v in vazby)
                    for e in B["arbor_elems"][a])
             or any(h.get("unasec") == a and set(h.get("nese", [])) & dial_el for h in B["doc"]["stroj"].get("hridele", []))
             and c in split_of]
        return g or list(col_arbors[c])
    carbs = {c: geo_arbors(c) for c in corder}
    hl = B["doc"].get("hlavicka", {})
    HR = {h["id"]: h for h in B["doc"]["stroj"].get("hridele", [])}
    konstr = B["doc"]["stroj"].get("konstrukce", {})
    je_ram = konstr.get("typ", "").endswith("ram")

    # --- pohon perem: pérovník (+ šnek/závitek) se kreslí místo závaží ---
    SPRING_T = ("pero", "perovnik", "snek", "zavitek")
    FUSEE_T = ("snek", "zavitek")
    def ptyp(e): return P.get(e, {}).get("typ")
    spring_vs = [v for v in vazby if v.get("typ") == "pohon"
                 and (ptyp(v.get("z")) in SPRING_T or ptyp(v.get("do")) in SPRING_T)]
    fusee_ids = {e for v in spring_vs for e in (v.get("z"), v.get("do")) if ptyp(e) in FUSEE_T}
    corder = list(corder)
    for v in spring_vs:                          # hřídel pérovníku bez kol → těsně před sloupec, který pohání
        cb, ct = B["col_of"](v.get("z")), B["col_of"](v.get("do"))
        if (ptyp(v.get("z")) == "perovnik" and cb in corder and ct in corder
                and cb != ct and not col_gears[cb]):
            corder.remove(cb)
            corder.insert(corder.index(ct), cb)

    LEFT = 150
    maxrow = max(list(row.values()) + [0])
    def gy(e): return Y0 + row.get(e, 0) * ROWH

    # poloměr kola ∝ roztečnému průměru (konstantní modul ve stroji), škálováno per-stroj
    zs = [p["zuby"] for p in P.values() if isinstance(p.get("zuby"), int)]
    zmax = max(zs) if zs else 1
    pitch = max((p.get("roztecny_prumer") or 0 for p in P.values()), default=0) if B["stacked"] else 0
    def rad(p):
        if pitch and p.get("roztecny_prumer"):
            return round(max(3.0, 62.0 * p["roztecny_prumer"] / pitch), 1)
        z = p.get("zuby")
        return round(max(3.0, 62.0 * z / zmax), 1) if isinstance(z, int) else 10.0

    # --- rozteč sloupců = středová vzdálenost záběru × MESH_FACTOR (1,0 = přímý záběr) ---
    def mesh_cd(ca, cb):                        # středová vzdálenost záběru mezi dvěma sloupci
        best = None
        for z, d in B["meshes"]:
            if {B["col_of"](z), B["col_of"](d)} == {ca, cb}:
                v = rad(P[z]) + rad(P[d])
                best = v if best is None else max(best, v)
        return best
    GAP_DEFAULT = 150
    ust_um = {u["id"]: u.get("umisteni", "ram") for u in B["doc"]["stroj"].get("ustroji", [])}
    def in_frame(c):
        bs = [P[g].get("ustroji") for g in col_gears[c] if g in P and P[g].get("ustroji")]
        return not any(ust_um.get(b) == "cifernik" for b in bs)
    cx = {}; x = float(LEFT)
    for i, c in enumerate(corder):
        if i:
            cd = mesh_cd(corder[i-1], c)
            x += max(104 if B["stacked"] else 30, (cd * MESH_FACTOR) if cd else GAP_DEFAULT)
            if not in_frame(c) and in_frame(corder[i-1]):      # první sloupec za rámem: až za stojkou a dělicí čarou
                last_in = max(cx[k] for k in corder[:i] if in_frame(k))
                wid = max([rad(P[g]) for g in col_gears[c]] + [10.0])
                x = max(x, last_in + 92 + 18 + wid + 16)
        cx[c] = round(x, 1)
    REG_TYPES = ("pocetnik", "stupnice", "srdcovka", "posuvka", "vypousteci-kolo",
                 "vypousteci-paka", "zaverna-paka", "zapadka-pocetniku", "sberaci-palec",
                 "kladivko", "cimbal", "zvon", "zarazka-natahu")
    n_free = sum(1 for e in P if B["arbor_of"].get(e) is None and P[e].get("typ") in REG_TYPES)
    W = max((max(cx.values()) if cx else LEFT) + 250 + (70 if n_free else 0), LEFT + 560)   # razítko se nesmí krýt s legendou
    if not styly.keep("legend"):                # bez legendy a razítka (prezentace) stačí užší plátno
        W = max((max(cx.values()) if cx else LEFT) + 200 + (70 if n_free else 0), LEFT + 360)
    if newer(B["doc"]) and styly.keep("title"): # dlouhý název se musí vejít
        for _ in range(3):                       # písmo stylu se odvíjí od šířky plátna
            styly.canvas(W)
            W = max(W, round(LEFT + len(T(hl.get("nazev", ""), i18n.TR.get(hl.get("nazev"), hl.get("nazev", "")))) * styly.F(21) * 0.53 + 20))
    styly.canvas(W)
    F = styly.F                                  # velikost písma v aktuálním stylu (web: beze změny)
    WEB = styly.is_web()
    G = styly.sym()                              # měřítko značek (glyfů) v aktuálním stylu
    def dF(v, size):                             # odstup, který roste s písmem (web: beze změny)
        return v if WEB else round(v * F(size) / size, 1)
    def gd(v):                                   # odstup, který roste se značkou (web: beze změny)
        return v if G == 1.0 else round(v * G, 1)

    def tw(txt, size):                           # odhad šířky textu (v EN podle přeloženého znění)
        t = str(txt)
        if LANG == "en": t = i18n.TR.get(t, t)
        return len(t) * F(size) * 0.52

    # --- typ kroku (pro odlišení krokového kola + štítek) ---
    krok_druh = next((p.get("druh") for p in P.values()
                      if p.get("typ") == "krok" and p.get("druh")), None)  # ber prvek s druhem, ne dle pořadí
    KROK_CS = {"vretenovy": "vřetenový", "foliotovy": "vřetenový (foliotový)",
               "kotvovy": "kotvový", "grahamuv": "Grahamův", "amantuv": "Amantův",
               "robertuv": "Robertův", "brocotuv": "Brocotův", "valeckovy": "cylindrový",
               "chronometrovy": "chronometrový", "volny-kotvovy": "volný kotvový", "hippuv": "Hippův"}

    # sloupec kotvy na vlastní hřídeli (kotva na hřídeli krokového kola se kreslí přímo nad ním)
    anchor_col = next((c for c in corder if not col_gears[c]
                       and any(P.get(e, {}).get("typ") == "kotva"
                               for a in col_arbors[c] for e in B["arbor_elems"][a])), None)
    if anchor_col:                               # mezi krokové kolo a kotvu se musí vejít štítek kroku
        ew = next((e for c in corder for e in col_gears[c] if P[e].get("typ") == "krokove-kolo"), None)
        c0 = B["col_of"](ew) if ew else None
        if c0 in cx and cx[anchor_col] > cx[c0]:
            need = rad(P[ew]) + 8 + tw("krok: " + KROK_CS.get(krok_druh, krok_druh or "—"), 10) + gd(16)
            more = round(max(0, need - (cx[anchor_col] - cx[c0])), 1)
            for c in corder[corder.index(anchor_col):]: cx[c] = round(cx[c] + more, 1)
            W = round(W + more, 1)
            if more: styly.canvas(W)

    # --- svorky ústrojí nad deskou: rozvržení popisků do řádků (bez překryvů) ---
    blk_cols = defaultdict(set)
    for c in corder:
        for g in col_gears[c]:
            u = P[g].get("ustroji")
            if u: blk_cols[u].add(c)
    brk = []                                     # (blok, x0, x1, popisek, šířka textu)
    for blk, cols in blk_cols.items():
        xs = [cx[c] for c in cols if c in cx]
        if not xs: continue
        nm = B["ust_name"].get(blk, blk)
        brk.append((blk, min(xs) - 26, max(xs) + 26, nm, tw(nm, 12.5)))
    lvl, spans = {}, []                          # překrývající se svorky → kratší o stupeň výš
    for blk, x0, x1, nm, w in sorted(brk, key=lambda b: -(b[2] - b[1])):
        k = 0
        while any(l == k and x0 < b1 and b0 < x1 for b0, b1, l in spans): k += 1
        lvl[blk] = k; spans.append((x0, x1, k))
    lvl_top = max(lvl.values()) if lvl else 0
    lab_x, lab_row, used = {}, {}, []            # popisek: střed x, řádek (0 = těsně nad svorkami)
    up_x = []                                    # svislice, které pásem popisků procházejí (trubky, vývody k ukazatelům)
    for c in corder:
        if c not in cx: continue
        if len(carbs[c]) > 1:
            up_x.append((cx[c] - 6 * len(carbs[c]), cx[c] + 6 * len(carbs[c])))
        elif any(v.get("typ") == "pohani" and B["col_of"](v.get("z")) == c and v.get("z") in row
                 and P.get(v.get("do"), {}).get("typ") not in MECH_CS for v in vazby):
            up_x.append((cx[c] - 3, cx[c] + 3))
    for blk, x0, x1, nm, w in sorted(brk, key=lambda b: (b[1] + b[2]) / 2):
        mid = min(max((x0 + x1) / 2, 8 + w / 2), W - 8 - w / 2)
        lo, hi = max(8 + w / 2, x0 - 40 + w / 2), min(W - 8 - w / 2, x1 + 40 - w / 2)
        cands = sorted({mid} | ({lo + t * (hi - lo) / 40 for t in range(41)} if hi > lo else set()),
                       key=lambda q: abs(q - mid))   # popisek smí svorku mírně přesáhnout
        def clear(q, r, lines):
            return not (any(rr == r and q - w / 2 < b1 + 10 and b0 - 10 < q + w / 2 for b0, b1, rr in used)
                        or (lines and any(q - w / 2 < b1 and b0 < q + w / 2 for b0, b1 in up_x)))
        lo2, hi2 = max(8 + w / 2, x0 + 10 - w / 2), min(W - 8 - w / 2, x1 - 10 + w / 2)
        wide = sorted(set(cands) | ({lo2 + t * (hi2 - lo2) / 60 for t in range(61)} if hi2 > lo2 else set()),
                      key=lambda q: abs(q - mid))    # vedle svislice smí popisek svorku přesáhnout víc
        pos = None
        for lines in (True, False):              # nejdřív i mimo svislice trubek, pak aspoň mimo ostatní popisky
            for r in range(6):
                pos = next((q for q in (wide if lines else cands) if clear(q, r, lines)), None)
                if pos is not None: break
            if pos is not None: break
        if pos is None: r, pos = 0, mid
        lab_x[blk], lab_row[blk] = round(pos, 1), r
        used.append((pos - w / 2, pos + w / 2, r))
    lab_rows = max(lab_row.values()) + 1 if lab_row else 1
    has_tubes = any(len(carbs[c]) > 1 for c in corder)
    # výška: popisky svorek mají vlastní pás mezi ukazateli (nahoře) a rámem (dole)
    shift = max(0, 7 * lvl_top + dF(15, 12.5) * (lab_rows - 1) + (7 if has_tubes else -6))
    TOP_PLATE, Y0 = TOP_PLATE0 + shift, Y00 + shift
    botPlate = Y0 + (maxrow + 1) * ROWH + 24
    H = botPlate + (170 if styly.keep("legend") else 130)    # bez legendy (prezentace) je pata nižší

    # --- barvy podle funkčního ústrojí (tlumená paleta na krémový papír) ---
    PALETTE = ["#2f6b6b", "#9a3b2e", "#5b4b8a", "#b5702a", "#33506b",
               "#3f7d56", "#6f7a2a", "#8a4b6b", "#4a6a8a"]
    blocks = [u["id"] for u in B["doc"]["stroj"].get("ustroji", [])]
    bclr = {b: PALETTE[i % len(PALETTE)] for i, b in enumerate(blocks)}
    def ec(e):
        return bclr.get(P.get(e, {}).get("ustroji"), INK)
    def cc(col):
        bs = [P[g].get("ustroji") for g in col_gears[col]
              if g in P and P[g].get("ustroji")]
        return bclr.get(bs[0], THIN) if bs else THIN

    # --- soustředné trubky: poloměr každé trubky kolem společné osy ---
    arbor_of = B["arbor_of"]
    r_tube = {}                                # (sloupec, hřídel) -> poloměr trubky (0 = střední osa)
    tube_top = {}                              # horní konec (čím vnitřnější, tím delší → výš)
    for c in corder:
        arbs = carbs[c]
        if len(arbs) > 1:
            kk = len(arbs)
            for i, a in enumerate(arbs):
                r_tube[c, a] = i * 6
                tube_top[c, a] = 120 - (kk - 1 - i) * dF(15, 10.5)
    def gx(e):                                 # kola jsou na společné ose (střed sloupce)
        c = B["col_of"](e)
        return cx[c] if c in cx else None

    # --- barva per hřídel/trubka (u soustředných osách každá trubka jinak) ---
    def name_(n):                                # název z modelu v jazyce výkresu
        return i18n.TR.get(n, n) if LANG == "en" else n
    TUBEPAL = ["#2e5e8c", "#2f7d5a", "#9a5a2e", "#6b4b8a", "#8a3b3b", "#3f7d7d"]
    aclr = {}
    for c in corder:
        arbs = carbs[c]
        if len(arbs) > 1:
            for i, a in enumerate(arbs):
                if newer(B["doc"]) and c in split_of and a in aclr: continue      # za deskou drží barvu hřídele
                aclr[a] = TUBEPAL[i % len(TUBEPAL)]
        elif arbs and not (c in split_of and arbs[0] in aclr):   # část hřídele za deskou drží barvu hřídele
            aclr[arbs[0]] = cc(c)
    def acol(e):
        return aclr.get(arbor_of.get(e), ec(e))
    def is_tube(c):
        return len(carbs[c]) > 1

    # sloupec vřetene: hřídel bez kol, která nese vřeteno (kolmá ke korunovému kolu)
    verge_col = next((c for c in corder if not col_gears[c]
                      and any(P.get(e, {}).get("typ") == "vreteno"
                              for a in col_arbors[c] for e in B["arbor_elems"][a])), None)
    extra_pos = {}                               # polohy prvků kreslených mimo řádky (šnek, pérovník)

    s = []
    tx = []                                      # texty se kreslí až nakonec (navrch), s podkladem v barvě papíru
    boxes = []                                   # obsazené obdélníky popisků (x0, y0, x1, y1)
    gobs = []                                    # obsazené obdélníky kresby (kola, záběry, značky)

    def L(*a):
        t = "".join(str(x) for x in a)
        if t.startswith("<text"):
            tx.append(styly.halo(t, PAPER))
            tx.append(t)
        else:
            s.append(t)

    def gO(x, y):                                # začátek zvětšené značky (web: nic)
        if G != 1.0: L(styly.g_open(x, y))
    def gC():
        if G != 1.0: L(styly.g_close())

    def tbox(x, y, txt, size, anchor="start"):
        w = tw(txt, size)
        x0 = x - w if anchor == "end" else (x - w / 2 if anchor == "middle" else x)
        return (x0, y - F(size) * 0.8, x0 + w, y + F(size) * 0.25)
    def is_free(b, pad=2):
        return not any(b[0] < o[2] + pad and o[0] - pad < b[2] and b[1] < o[3] + pad and o[1] - pad < b[3]
                       for o in boxes)
    def hit(b, lst, pad=1):
        return any(b[0] < o[2] + pad and o[0] - pad < b[2] and b[1] < o[3] + pad and o[1] - pad < b[3]
                   for o in lst)
    def ovl(b, lst):
        return sum(max(0, min(b[2], o[2]) - max(b[0], o[0])) * max(0, min(b[3], o[3]) - max(b[1], o[1]))
                   for o in lst)
    def put(cands, txt, size, attrs):
        """Popisek na první volné místo z kandidátů [(x, y, anchor)…]: nejdřív mimo popisky i kresbu,
        pak aspoň mimo popisky; když není volné nic, tam, kde se kryje nejméně."""
        bs = [tbox(c[0], c[1], txt, size, c[2]) for c in cands]
        ok = [i for i, b in enumerate(bs) if b[0] >= 4 and b[2] <= W - 4] or list(range(len(bs)))
        i = next((i for i in ok if is_free(bs[i]) and not hit(bs[i], gobs)), None)
        if i is None: i = next((i for i in ok if is_free(bs[i])), None)
        if i is None: i = min(ok, key=lambda k: ovl(bs[k], boxes) * 4 + ovl(bs[k], gobs))
        pick = cands[i]
        boxes.append(tbox(pick[0], pick[1], txt, size, pick[2]))
        L(f'<text x="{round(pick[0],1)}" y="{round(pick[1],1)}" font-size="{size}" text-anchor="{pick[2]}" '
          f'{attrs}>{esc(txt)}</text>')

    L(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
      f'font-family="{styly.FONT}" role="img">')
    L(f'<title>{esc(hl.get("nazev",""))}</title><desc>Schématická elevace soukolí '
      f'(horonotace, vrstva C).</desc>')
    L(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    L(f'<defs><marker id="ar" markerWidth="9" markerHeight="9" refX="7" refY="3" '
      f'orient="auto"><path d="M0,0 L7,3 L0,6 z" fill="{OUT}"/></marker></defs>')

    # rohové razítko (titulek dole vpravo, jako v knize) + nahoře
    if styly.keep("title"):
        L(f'<text x="{LEFT}" y="38" font-size="21" fill="{INK}">{esc(hl.get("nazev",""))}</text>')
    sub = " · ".join(filter(None, [hl.get("autor",""), hl.get("datace","")]))
    if len(sub) > 92 and (not B["stacked"] or tw(sub, 12) > W - LEFT - 20): sub = sub[:92].rsplit(" ", 1)[0] + "…"
    if not WEB and tw(sub, 12) > W - LEFT - 20:  # větší písmo: podtitul zkrátit na šířku plátna
        n = int((W - LEFT - 20) / (F(12) * 0.52)) - 1
        sub = sub[:n].rsplit(" ", 1)[0] + "…"
    if styly.keep("title"):                      # podtitul jde s titulkem (prezentace ho ponechává)
        L(f'<text x="{LEFT}" y="59" font-size="12" fill="{THIN}">{esc(sub)}</text>')

    # --- desky / rám: jen kolem strojové části; komplikace na straně ciferníku jsou mimo ---
    inframe = [c for c in corder if in_frame(c)]
    outframe = [c for c in corder if not in_frame(c)]
    rx0 = LEFT - 70
    rx1 = ((max(cx[c] for c in inframe) + 92) if inframe
           else (cx[corder[-1]] + 95 if corder else rx0 + 200))
    if je_ram:
        L(f'<rect x="{rx0}" y="{TOP_PLATE}" width="{rx1-rx0}" height="{botPlate-TOP_PLATE}" '
          f'fill="none" stroke="{INK}" stroke-width="2.4"/>')
        for px in (rx0, rx1):
            L(f'<line x1="{px}" y1="{TOP_PLATE-6}" x2="{px}" y2="{botPlate+6}" stroke="{INK}" stroke-width="4.5"/>')
            L(f'<circle cx="{px}" cy="{TOP_PLATE-6}" r="4" fill="{INK}"/>')      # hlava závlačky
        lab = "Rám — klecový" if "klec" in konstr.get("typ","") else "Rám — flatbed"
        L(f'<text x="{rx0+4}" y="{TOP_PLATE-12}" font-size="12" fill="{THIN}" font-style="italic">{lab}</text>')
    else:
        for yy in (TOP_PLATE, botPlate):
            L(f'<line x1="{rx0}" y1="{yy}" x2="{rx1}" y2="{yy}" stroke="{INK}" stroke-width="2.2"/>')
            L(f'<text x="{rx1}" y="{yy-5}" font-size="12" fill="{THIN}" text-anchor="end" font-style="italic">deska</text>')
    if outframe:                                  # oblast mimo rám (strana ciferníku)
        ox0 = rx1 + 18
        L(f'<line x1="{ox0}" y1="{TOP_PLATE-6}" x2="{ox0}" y2="{botPlate+6}" '
          f'stroke="{THIN}" stroke-width="1" stroke-dasharray="3 4"/>')
        L(f'<text x="{ox0+8}" y="{TOP_PLATE-12}" font-size="11.5" fill="{THIN}" '
          f'font-style="italic">na straně ciferníku (mimo rám)</text>')
        boxes.append(tbox(ox0 + 8, TOP_PLATE - 12, "na straně ciferníku (mimo rám)", 11.5))

    # --- svorky podsystémů nad deskou (rozvržení popisků viz výše) ---
    band = TOP_PLATE - 30
    for blk, x0, x1, nm, w in brk:
        clr = bclr.get(blk, THIN)
        by_ = band - 7 * lvl.get(blk, 0)
        lx, ly = lab_x[blk], band - 5 - 7 * lvl_top - dF(15, 12.5) * lab_row[blk]
        L(f'<path d="M{x0},{band+8} L{x0},{by_} L{x1},{by_} L{x1},{band+8}" '
          f'fill="none" stroke="{clr}" stroke-width="1.2"/>')
        if lab_row[blk] or lvl.get(blk, 0) < lvl_top:      # popisek o řádek výš → krátké vodítko ke svorce
            gx_ = min(max(lx, x0 + 4), x1 - 4)
            if not any(rr < lab_row[blk] and b0 - 4 < gx_ < b1 + 4 for b0, b1, rr in used):
                L(f'<line x1="{round(gx_,1)}" y1="{by_}" x2="{round(gx_,1)}" y2="{ly+4}" '
                  f'stroke="{clr}" stroke-width="0.8" stroke-opacity="0.7"/>')
        L(f'<text x="{lx}" y="{ly}" font-size="12.5" fill="{clr}" '
          f'text-anchor="middle">{esc(nm)}</text>')
        target(blk, lx, ly-4, w/2, 8)
        boxes.append(tbox(lx, ly, nm, 12.5, "middle"))

    # --- rameno (unášeč) planetového soukolí: klec na hřídeli `unasec`, která nese další hřídele ---
    span = {}                                    # sloupec unášených hřídelí -> (y horního, y dolního ložiska)
    arms = []                                    # (hřídel ramene, x osy, [sloupce], y nahoře, y dole)
    def inner(a): return 1 + max([inner(b) for b in HR if HR[b].get("unasec") == a and b != a
                                  and any(q.get("unasec") == b for q in HR.values())] or [0])
    # dict.fromkeys drží pořadí ze zápisu, takže dvě stejně hluboká ramena se kreslí vždy stejně
    for a in sorted(dict.fromkeys(h["unasec"] for h in HR.values() if h.get("unasec") in HR), key=inner, reverse=True):
        for side_ in (True, False):              # v rámu a na straně ciferníku má rameno každé svou klec
            cols = [c for c in corder if c in B["carried"](a) and in_frame(c) == side_]
            ca = next((c for c in corder if a in col_arbors[c] and in_frame(c) == side_), None) \
                or next((c for c in corder if a in col_arbors[c]), None)
            rows_ = [row[e] for c in cols for h in col_arbors[c] for e in B["arbor_elems"][h] if e in row]
            if ca is None or not rows_: continue
            pad = 9 * (inner(a) - 1)             # rameno na rameni: vnější klec o kus větší
            y0, y1 = Y0 + min(rows_) * ROWH - 30 - pad, Y0 + max(rows_) * ROWH + 27 + pad
            arms.append((a, cx[ca] + r_tube.get((ca, a), 0), cols, y0, y1))
            for c in cols: span[c] = (y0, y1)
    for a, xa, cols, y0, y1 in arms:
        clr = aclr.get(a, THIN)
        wid = lambda c: max([rad(P[g]) for g in col_gears[c]] + [10.0])
        lo, hi = min([xa] + [cx[c] - wid(c) - 14 for c in cols]), max([xa] + [cx[c] + wid(c) + 14 for c in cols])
        L(f'<rect x="{round(lo,1)}" y="{y0}" width="{round(hi-lo,1)}" height="{y1-y0}" fill="{clr}" fill-opacity="0.05"/>')
        for yy in (y0, y1):
            L(f'<line x1="{round(lo,1)}" y1="{yy}" x2="{round(hi,1)}" y2="{yy}" stroke="{clr}" stroke-width="3"/>')
            L(f'<rect x="{xa-4}" y="{yy-4}" width="8" height="8" fill="{clr}"/>')       # rameno je na své hřídeli napevno
            gobs.append((lo, yy - 3, hi, yy + 3))
        for xx in ([lo] if lo < xa else []) + ([hi] if hi > xa else []):                  # sloupky klece
            L(f'<line x1="{round(xx,1)}" y1="{y0}" x2="{round(xx,1)}" y2="{y1}" stroke="{clr}" stroke-width="2" stroke-dasharray="9 3"/>')
        per = HR[a].get("perioda")
        lab = T("rameno", "arm") + (f" ({per})" if per else "")
        put([(hi - 6, y1 + 14, "end"), (hi - 6, y0 - 8, "end"), (lo + 24, y1 + 14, "start")], lab, 10.5,
            f'font-style="italic" fill="{clr}"')

    # --- hřídele / soustředné trubky (vnořené kolem společné osy) ---
    free_top = {c for c in span if not any(v.get("typ") == "pohani" and B["col_of"](v.get("z")) == c
                and P.get(v.get("do"), {}).get("typ") not in MECH_CS for v in vazby)}   # na rameni a bez ukazatele
    for c in corder:
        x = cx[c]; arbs = carbs[c]
        if len(arbs) > 1:                                     # soustředná sestava kolem osy
            rmax = max(r_tube[c, a] for a in arbs)
            for a in arbs:
                r = r_tube[c, a]; clr = aclr[a]
                top = span[c][0] if c in free_top else tube_top[c, a]    # různě dlouhé (teleskopicky)
                walls = (0,) if r == 0 else (-r, r)           # střední hřídel = jedna osa; ostatní = trubka (dvě stěny)
                for w in walls:
                    bottom = span[c][1] if c in span else botPlate
                    target(a, x+w, (top+bottom)/2, 3, abs(bottom-top)/2)
                    L(f'<line x1="{x+w}" y1="{span[c][1] if c in span else botPlate}" x2="{x+w}" y2="{top}" '
                      f'stroke="{clr}" stroke-width="1.2"/>')
            for yy in (span[c] if c in span else (TOP_PLATE, botPlate)):      # společné ložisko sestavy
                L(f'<line x1="{x-rmax-2}" y1="{yy}" x2="{x+rmax+2}" y2="{yy}" stroke="{INK}" stroke-width="1.8"/>')
        else:                                                 # plný hřídel = jedna čára
            a = arbs[0]; clr = aclr.get(a, cc(c))
            b0, b1 = span.get(c, (TOP_PLATE, botPlate))       # ložiska: v deskách, nebo v rameni
            L(f'<line x1="{x}" y1="{b0}" x2="{x}" y2="{b1}" '
              f'stroke="{clr}" stroke-opacity="0.6" stroke-width="1.2"/>')
            target(a, x, (b0+b1)/2, 4, abs(b1-b0)/2)
            for yy in (b0, b1):
                L(f'<line x1="{x-4.5}" y1="{yy}" x2="{x+4.5}" y2="{yy}" stroke="{INK}" stroke-width="1.8"/>')

    for c in corder:                             # úsečky kol = překážky pro popisky a značky
        for g in col_gears[c]:
            if g in row:
                r_ = rad(P[g])
                gobs.append((cx[c] - r_ - 3, gy(g) - 7, cx[c] + r_ + 3, gy(g) + 7))

    # --- záběry: spoj od obvodu k obvodu (roztečná kružnice ke kružnici) ---
    mesh_v = {(v.get("z"), v.get("do")): v for v in vazby if v.get("typ") == "zaber"}
    for z, d in B["meshes"]:
        cz, cd = B["col_of"](z), B["col_of"](d)
        if cz not in cx or cd not in cx:        # kolo mimo hřídel — přeskoč
            continue
        x1, x2 = gx(z), gx(d)
        y1, y2 = gy(z), gy(d)
        r1, r2 = rad(P[z]), rad(P[d])
        if x1 <= x2: sx, ex = x1 + r1, x2 - r2
        else:        sx, ex = x1 - r1, x2 + r2
        xm = (sx + ex) / 2
        mv = mesh_v.get((z, d), {})
        dash = ' stroke-dasharray="5 3"' if mv.get("druh") == "krokovy" else ""   # krokový převod
        L(f'<path d="M{sx},{y1} H{xm} V{y2} H{ex}" fill="none" stroke="{INK}" stroke-width="1.4"{dash}/>')
        gobs.append((min(sx, xm), y1 - 2, max(sx, xm), y1 + 2))
        gobs.append((xm - 2, min(y1, y2), xm + 2, max(y1, y2)))
        gobs.append((min(ex, xm), y2 - 2, max(ex, xm), y2 + 2))
        L(f'<line x1="{xm-3}" y1="{(y1+y2)/2-3}" x2="{xm+3}" y2="{(y1+y2)/2+3}" stroke="{INK}" stroke-width="1"/>')
        if mv.get("uhel"):                      # osy nejsou rovnoběžné (příčné kolo)
            L(f'<text x="{round(xm+5,1)}" y="{round((y1+y2)/2+dF(12, 9),1)}" font-size="9" fill="{THIN}" '
              f'font-style="italic">{mv["uhel"]:g}°</text>')
            if newer(B["doc"]): boxes.append(tbox(xm + 5, (y1 + y2) / 2 + dF(12, 9), f'{mv["uhel"]:g}°', 9))

    # (hrany spouštění/blokování se kreslí níže — sjednoceně i s volnými prvky)

    # --- kola: úsečka = roztečný průměr (délka ∝ z), koncové čepy, náboj ---
    def gear(x, y, p, clr, escape=None):
        z = p.get("zuby"); r = rad(p)
        if regions is not None:
            regions.append(dict(id=p["id"], x=x, y=y, rx=max(7, r), ry=8))
        L(f'<line x1="{x-r}" y1="{y}" x2="{x+r}" y2="{y}" stroke="{clr}" stroke-width="1.9"/>')   # rozteč. úsečka
        for ex, sgn in ((x - r, 1), (x + r, -1)):                                                  # konce: čep / krokový zub / kolík
            if escape in ("pin", "pinend"):                                                        # kolíčkové kolo (Amant/Robert) / kolíky
                L(f'<circle cx="{ex}" cy="{y}" r="2.3" fill="{clr}"/>')
            elif escape in ("saw", "ratchet"):                                                     # krokové kolo / pilové zuby
                L(f'<path d="M{ex},{y+5} L{ex},{y-5} L{ex+sgn*6},{y-1}" fill="none" stroke="{clr}" stroke-width="1.4"/>')
            elif escape == "star":                                                                 # hvězdice — hrot paprsku
                L(f'<path d="M{ex},{y-4} L{ex-sgn*7},{y} L{ex},{y+4}" fill="none" stroke="{clr}" stroke-width="1.3"/>')
            elif escape == "bevel":                                                                # kuželové kolo — šikmý věnec
                L(f'<line x1="{ex-sgn*3}" y1="{y-5}" x2="{ex+sgn*3}" y2="{y+5}" stroke="{clr}" stroke-width="1.6"/>')
            elif escape == "worm":                                                                 # šnekové kolo — vydutý věnec
                L(f'<path d="M{ex-sgn*2},{y-6} Q{ex+sgn*4},{y} {ex-sgn*2},{y+6}" fill="none" stroke="{clr}" stroke-width="1.6"/>')
            elif escape == "inner":                                                                # vnitřní ozubení — zuby dovnitř
                L(f'<path d="M{ex+sgn*6},{y+6} H{ex} V{y}" fill="none" stroke="{clr}" stroke-width="1.6"/>')
            elif escape == "contrate":                                                             # příčné kolo — zuby na čele
                L(f'<line x1="{ex}" y1="{y}" x2="{ex}" y2="{y+8}" stroke="{clr}" stroke-width="1.3"/>')
            else:
                L(f'<line x1="{ex}" y1="{y-5}" x2="{ex}" y2="{y+5}" stroke="{clr}" stroke-width="1.3"/>')
        ny = (y + dF(15, 12.5)) if escape in ("pin", "saw") else (y - 8)   # u krokového kola číslo pod úsečkou (nad ní je kotva)
        if z is not None:
            if p.get("jistota") == "predpoklad": z = f"({z})"          # jen domněnka autora zápisu
            L(f'<text x="{x}" y="{ny}" font-size="12.5" font-style="italic" fill="{INK}" text-anchor="middle">{z}</text>')
            boxes.append(tbox(x, ny, z, 12.5, "middle"))
            if regions is not None:
                left, top, right, bottom = boxes[-1]
                regions.append(dict(id=p["id"], x=x, y=(top + bottom) / 2,
                                    rx=(right - left) / 2, ry=(bottom - top) / 2))
        else:
            L(f'<text x="{x+8}" y="{y+4}" font-size="11" font-style="italic" fill="{THIN}">?</text>')
            if newer(B["doc"]): boxes.append(tbox(x + 8, y + 4, "?", 11))

    def sector(x, y, p, clr, side_):             # ozubený segment: jen rameno na straně záběru, zbytek kruhu tečkovaně
        r = rad(p)
        if regions is not None:
            regions.append(dict(id=p["id"], x=x + side_ * r / 2, y=y, rx=r / 2, ry=8))
        L(f'<line x1="{x}" y1="{y}" x2="{x+side_*r}" y2="{y}" stroke="{clr}" stroke-width="1.9"/>')
        L(f'<line x1="{x}" y1="{y}" x2="{x-side_*r}" y2="{y}" stroke="{clr}" stroke-width="0.8" stroke-dasharray="1 4"/>')
        L(f'<line x1="{x+side_*r}" y1="{y-7}" x2="{x+side_*r}" y2="{y+7}" stroke="{clr}" stroke-width="1.8"/>')
        lab = f'{p["zuby"]}' + (f' ({p["zuby_segmentu"]})' if p.get("zuby_segmentu") else "") if p.get("zuby") else "?"
        put([(x + side_ * r / 2, y - 8, "middle")], lab, 12.5, f'font-style="italic" fill="{INK}"')
        put([(x + side_ * r / 2, y + 6 + F(10), "middle"), (x - side_ * 8, y - 8, "end" if side_ > 0 else "start")],
            T("segment", "sector"), 10, f'fill="{THIN}"')

    def mech(x, y, p, clr):                      # značky součástí 0.3 na hřídeli
        t = p.get("typ")
        gO(x, y)
        if t not in ("sroub-bez-konce", "rameno"):
            target(p["id"], x, y, 15*G, 9*G)
        if t == "sroub-bez-konce":
            if regions is not None:
                regions.append(dict(id=p["id"], x=x, y=y, rx=5 * G, ry=11 * G))
            L(f'<rect x="{x-5}" y="{y-11}" width="10" height="22" fill="{PAPER}" stroke="{clr}" stroke-width="1.3"/>')
            for q in range(-9, 8, 4):
                L(f'<line x1="{x-5}" y1="{y+q}" x2="{x+5}" y2="{y+q+3}" stroke="{clr}" stroke-width="1"/>')
        elif t == "vacka":                       # kotouč s proměnným poloměrem
            L(f'<path d="M{x},{y-7} C{x+20},{y-9} {x+20},{y+9} {x},{y+7} C{x-9},{y+6} {x-9},{y-6} {x},{y-7} z" '
              f'fill="{PAPER}" stroke="{clr}" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="1.8" fill="{clr}"/>')
        elif t == "paka":                        # dvouramenná páka na čepu
            L(f'<path d="M{x-15},{y+6} L{x},{y} L{x+15},{y+6}" fill="none" stroke="{clr}" stroke-width="2"/>'
              f'<circle cx="{x}" cy="{y}" r="2.6" fill="{PAPER}" stroke="{clr}" stroke-width="1.3"/>')
        elif t == "kladka":
            L(f'<path d="M{x-12},{y-5} L{x-8},{y} L{x-12},{y+5} M{x+12},{y-5} L{x+8},{y} L{x+12},{y+5} M{x-8},{y} H{x+8}" '
              f'fill="none" stroke="{clr}" stroke-width="1.5"/>')
        elif t == "hraci-valec":
            L(f'<rect x="{x-20}" y="{y-10}" width="40" height="20" fill="{PAPER}" stroke="{clr}" stroke-width="1.5"/>')
            for i, (dx, dy_) in enumerate(((-14, -5), (-7, 3), (0, -3), (7, 5), (14, -4), (-12, 6), (4, -7))):
                L(f'<circle cx="{x+dx}" cy="{y+dy_}" r="1.4" fill="{clr}"/>')
        elif t == "rameno" and not any(a == arbor_of.get(p["id"]) for a, *_ in arms):
            L(f'<line x1="{x-18}" y1="{y}" x2="{x+18}" y2="{y}" stroke="{clr}" stroke-width="3"/>')
        gC()
        if t == "rameno" and any(a == arbor_of.get(p["id"]) for a, *_ in arms): return    # kreslí ho klec
        lab = T(MECH_CS[t], MECH_EN[t])
        if t == "sroub-bez-konce" and p.get("chody"):
            n = p["chody"]
            lab += T(f", {n} " + ("chod" if n == 1 else "chody" if n < 5 else "chodů"), f", {n} start" + ("s" if n > 1 else ""))
        if p.get("pocet"): lab += f" ({p['pocet']}×)"
        w = {"hraci-valec": 24, "vacka": 18, "paka": 19, "kladka": 16}.get(t, 10)
        put([(x + gd(w), y + 4, "start"), (x + gd(w), y + 4 + dF(13, 10), "start"), (x - gd(w), y + 4, "end"),
             (x, y + gd(12) + F(10), "middle"), (x, y - gd(14), "middle")], lab, 10, f'fill="{THIN}"')
        gobs.append((x - gd(w), y - gd(11), x + gd(w), y + gd(11)))

    # ne-gear prvky na hřídeli (kotva, šnek…) -> drobná značka
    late = []                                    # součásti 0.3 až po kolech, ať jejich popisky vidí počty zubů
    for c in corder:
        coax = len(col_arbors[c]) > 1
        x = cx[c]
        for a in col_arbors[c]:
            for e in B["arbor_elems"][a]:
                p = P.get(e, {})
                if B["col_of"](e) != c and (B["is_gear"](e) or newer(B["doc"])):
                    continue                             # kolo patří do druhé části téže hřídele (za deskou)
                t_ = p.get("typ")
                if t_ == "segment":
                    mate = next((d if z == e else z for z, d in B["meshes"] if e in (z, d)), None)
                    xm_ = gx(mate) if mate else None
                    late.append((sector, (x, gy(e), p, acol(e), -1 if xm_ is not None and xm_ < x else 1)))
                    continue
                if t_ in MECH_CS:
                    if t_ in ("vstup", "vystup"):        # pohyb přichází z jiného stroje / odchází do něj: šipka pod deskou
                        xo = x + r_tube.get((c, a), 0) + (gd(12) if t_ == "vystup" and any(
                            P.get(q, {}).get("typ") == "vstup" for q in B["arbor_elems"][a]) else 0)
                        ya, yb = botPlate + 8, botPlate + 30
                        target(e, xo, (ya+yb)/2, 6, 12)
                        if t_ == "vystup": ya, yb = yb, ya
                        sg = 1 if yb > ya else -1
                        L(f'<line x1="{xo}" y1="{yb}" x2="{xo}" y2="{ya+sg*6}" stroke="{OUT}" stroke-width="2"/>')
                        L(f'<path d="M{xo},{ya} l-4,{sg*7} h8 z" fill="{OUT}"/>')
                        ref = p.get("odkud") or p.get("kam") or {}
                        lab = T(MECH_CS[t_], MECH_EN[t_]) + (f': {name_(p["ukazuje"])}' if p.get("ukazuje") else
                              f' ({HR[a]["perioda"]})' if HR.get(a, {}).get("perioda") else "")
                        put([(xo + 8, botPlate + 24, "start"), (xo - 8, botPlate + 24, "end")], lab, 10.5, f'fill="{OUT}"')
                        if ref and styly.keep("fine"):
                            put([(xo + 8, botPlate + 24 + dF(12, 9), "start"), (xo - 8, botPlate + 24 + dF(12, 9), "end")],
                                ("← " if t_ == "vstup" else "→ ") + re.sub(r"\.ya?ml$", "", ref["soubor"]), 9, f'fill="{THIN}"')
                    else:
                        late.append((mech, (x, gy(e), p, acol(e))))
                    continue
                if B["is_gear"](e):
                    yy = gy(e); clr = acol(e)
                    es = ("pin" if krok_druh in ("amantuv", "robertuv") else "saw") \
                        if p.get("typ") == "krokove-kolo" else None
                    if p.get("typ") == "korunove-kolo": es = "saw"          # korunové kolo = krokové kolo vřetenového kroku
                    oz = p.get("ozubeni") or {"koliky": "koliky", "hvezdice": "hvezdice"}.get(p.get("typ"))
                    ends = es or {"koliky": "pinend", "hvezdice": "star", "rohatkove": "ratchet",
                                  "pricne": "contrate", "kuzelove": "bevel", "snekove": "worm",
                                  "vnitrni": "inner"}.get(oz)
                    gear(x, yy, p, clr, ends)
                    fric = p.get("ulozeni") == "treci"   # třecí uložení: prázdný kroužek místo klínu
                    if HR.get(a, {}).get("pohyb") == "pevny":       # stojí: místo klínu šrafa pevného bodu
                        L(f'<path d="M{x-9},{yy+4} H{x+9} M{x-8},{yy+9} l4,-5 M{x-3},{yy+9} l4,-5 M{x+2},{yy+9} l4,-5" '
                          f'fill="none" stroke="{clr}" stroke-width="1.2"/>')
                        put([(x - rad(p) - 5, yy + 4, "end"), (x - rad(p) - 5, yy + 16, "end")],
                            T("stojí", "fixed"), 10, f'font-style="italic" fill="{clr}"')
                    elif p.get("ulozeni") == "volne":
                        pass                             # volně na hřídeli: bez klínu
                    elif coax:                           # klín na poloměru VLASTNÍ trubky (osa = jeden uprostřed)
                        rt = r_tube.get((c, a), 0)
                        for k in ((0,) if rt == 0 else (-rt, rt)):
                            if fric: L(f'<circle cx="{x+k}" cy="{yy}" r="3.6" fill="{PAPER}" stroke="{clr}" stroke-width="1.3"/>')
                            else: L(f'<rect x="{x+k-3}" y="{yy-3}" width="6" height="6" fill="{clr}"/>')
                    elif fric:
                        L(f'<circle cx="{x}" cy="{yy}" r="3.6" fill="{PAPER}" stroke="{clr}" stroke-width="1.3"/>')
                    else:                                # plný hřídel: náboj ve středu
                        L(f'<rect x="{x-3}" y="{yy-3}" width="6" height="6" fill="{clr}"/>')
                    if es:                               # štítek druhu kroku u krokového kola
                        lab = "krok: " + KROK_CS.get(krok_druh, krok_druh or "—")
                        ly_ = yy - 7 if (verge_col and p.get("typ") == "korunove-kolo") or anchor_col else yy + 3
                        if WEB:
                            L(f'<text x="{round(x+rad(p)+8,1)}" y="{ly_}" '
                              f'font-size="10" font-style="italic" fill="{clr}">{esc(lab)}</text>')
                            boxes.append(tbox(x + rad(p) + 8, ly_, lab, 10))
                        else:                    # větší písmo: štítek tam, kde se nekryje (i pod čárou)
                            put([(x + rad(p) + 8, ly_, "start"),
                                 (x + rad(p) + 8, yy + 6 + F(10), "start"),
                                 (x + rad(p) + 8, yy - 9 - F(10), "start"),
                                 (x - rad(p) - 8, yy + 3, "end")],
                                lab, 10, f'font-style="italic" fill="{clr}"')
                elif p.get("typ") in ("kotva",):
                    target(e, x, gy(e)-9*G, 11*G, 10*G)     # kotva NAD krokovým kolem (ramena + palety + čep)
                    y = gy(e)
                    gO(x, y)
                    L(f'<path d="M{x-9},{y-3} L{x},{y-17} L{x+9},{y-3}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
                    L(f'<line x1="{x-9}" y1="{y-6}" x2="{x-6}" y2="{y-1}" stroke="{INK}" stroke-width="2.3"/>')
                    L(f'<line x1="{x+9}" y1="{y-6}" x2="{x+6}" y2="{y-1}" stroke="{INK}" stroke-width="2.3"/>')
                    L(f'<circle cx="{x}" cy="{y-17}" r="1.8" fill="{INK}"/>')
                    gC()
                elif p.get("typ") == "snek" and e not in fusee_ids:   # šnekový převod (závitek kreslí pohon)
                    y = gy(e)
                    gO(x, y)
                    L(f'<rect x="{x-4}" y="{y-7}" width="8" height="14" fill="none" stroke="{INK}" stroke-width="1.2"/>')
                    for t in range(-5, 6, 3):
                        L(f'<line x1="{x-4}" y1="{y+t}" x2="{x+4}" y2="{y+t+2}" stroke="{INK}" stroke-width="0.8"/>')
                    gC()
                    L(f'<text x="{x+gd(9)}" y="{y+3}" font-size="10.5" fill="{THIN}">šnek (fáze)</text>')
                elif p.get("typ") == "koliky":       # kolík mimo záběr (zvedá kladivo)
                    y = gy(e)
                    L(f'<circle cx="{x+9}" cy="{y+7}" r="2.3" fill="{acol(e)}"/>')
                elif p.get("typ") in BICI:
                    y = gy(e)
                    target(e, x, y, 7*G, 7*G)
                    gO(x, y)
                    L(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{INK}" stroke-width="1.3"/>')
                    L(f'<line x1="{x-5}" y1="{y}" x2="{x+5}" y2="{y}" stroke="{INK}" stroke-width="0.8"/>')
                    gC()
                    nm = p.get("druh") or p.get("typ")
                    if LANG != "en":                 # the slug is the English key for i18n.localize
                        nm = BICI_CS.get(nm, nm)
                    put([(x + gd(10), y + 3, "start"), (x + gd(10), y + dF(15, 10), "start"), (x - gd(10), y + 3, "end"),
                         (x + gd(10), y - dF(9, 10), "start"), (x - gd(10), y + dF(15, 10), "end")], nm, 10, f'fill="{THIN}"')

    for fn, args in late: fn(*args)

    # --- ukazovací soustava: koaxiální trubky + vazba každého kola na jeho ukazatel ---
    out_by_col = defaultdict(list)
    for v in vazby:
        if v.get("typ") == "pohani" and P.get(v.get("do"), {}).get("typ") not in MECH_CS:
            src = v.get("z")
            c = B["col_of"](src)
            if c in cx and (src in row or newer(B["doc"]) and arbor_of.get(src) in carbs[c]):
                out_by_col[c].append((src, P.get(v.get("do"), {}), v.get("do")))
            elif newer(B["doc"]):                # nic nesmí z výkresu zmizet mlčky
                print(f"⚠ ukazatel {v.get('do')} není ve výkresu: prvek {src}, který ho pohání, nemá místo na žádné hřídeli",
                      file=sys.stderr)
    late_out = []                                # popisky „▲ …" se umístí, až jsou známé popisky trubek
    for c, outs in out_by_col.items():
        x = cx[c]
        outs.sort(key=lambda o: row.get(o[0], 0))
        k = len(outs)
        multi_tube = len(carbs[c]) > 1          # víc trubek na společné ose
        coax = multi_tube or k > 1
        if coax and not multi_tube:             # sdílený ciferník (jedno kolo → víc ukazatelů)
            L(f'<circle cx="{x}" cy="{DCY}" r="{DIAL_R}" fill="{PAPER}" stroke="{cc(c)}" stroke-width="1.3"/>')
            L(f'<circle cx="{x}" cy="{DCY}" r="2" fill="{cc(c)}"/>')
        for i, (src, tgt, tid) in enumerate(outs):
            scol = acol(src)                     # barva této dráhy (trubky)
            name = tgt.get("ukazuje") or tgt.get("druh") or tid
            if multi_tube and newer(B["doc"]):   # víc ukazatelů na téže trubce: jeden společný popisek
                same = [o for o in outs if arbor_of[o[0]] == arbor_of[src]]
                if same[0][2] != tid: continue
                name = ", ".join(str(name_(o[1].get("ukazuje") or o[1].get("druh") or o[2])) for o in same)
            if multi_tube:                       # ukazatel VYCHÁZÍ ze své trubky (z její stěny), ne ze středu
                a2 = arbor_of[src]; ty = tube_top[c, a2]; ox = x + r_tube[c, a2]
                L(f'<circle cx="{ox}" cy="{ty}" r="2.8" fill="{scol}"/>')                         # objímka na konci trubky
                L(f'<line x1="{ox}" y1="{ty}" x2="{ox+24}" y2="{ty}" stroke="{scol}" stroke-width="2"/>')  # ručka
                L(f'<path d="M{ox+24},{ty-3} l6,3 l-6,3 z" fill="{scol}"/>')                      # hrot
                L(f'<text x="{ox+34}" y="{ty+3}" font-size="10.5" fill="{scol}">{esc(name)}</text>')   # ukazatel
                target(tid, ox+15, ty, 16, 5)
                boxes.append(tbox(ox + 34, ty + 3, name, 10.5))
            elif coax:                           # jedno kolo, víc ukazatelů: ciferník s ručkami
                ang = math.radians(-90 + (i - (k - 1) / 2) * 44)
                hx, hy = x + (DIAL_R - 2) * math.cos(ang), DCY + (DIAL_R - 2) * math.sin(ang)
                target(tid, (hx+x)/2, (hy+DCY)/2, DIAL_R/2, 3, math.degrees(ang))
                dx = (i - (k - 1) / 2) * 8
                L(f'<line x1="{x+dx}" y1="{gy(src)}" x2="{x+dx}" y2="{DCY+DIAL_R}" stroke="{scol}" stroke-width="1.3"/>')
                L(f'<line x1="{x+dx}" y1="{DCY+DIAL_R}" x2="{x}" y2="{DCY}" stroke="{scol}" stroke-opacity="0.7" stroke-width="0.7"/>')
                L(f'<line x1="{x}" y1="{DCY}" x2="{round(hx,1)}" y2="{round(hy,1)}" stroke="{scol}" stroke-width="2"/>')
                lx, ly = x + (DIAL_R + 8) * math.cos(ang), DCY + (DIAL_R + 8) * math.sin(ang)
                rgt = math.cos(ang) >= 0
                L(f'<text x="{round(lx + (4 if rgt else -4),1)}" y="{round(ly+3,1)}" font-size="11" '
                  f'fill="{scol}" text-anchor="{"start" if rgt else "end"}">{esc(name)}</text>')
                boxes.append(tbox(lx + (4 if rgt else -4), ly + 3, name, 11, "start" if rgt else "end"))
            else:
                L(f'<line x1="{x}" y1="{gy(src)}" x2="{x}" y2="{DCY+2}" stroke="{scol}" stroke-width="1.3"/>')
                target(tid, x, DCY-6, 14, 8)
                late_out.append((x, name, scol))

    for x, name, scol in late_out:
        lab = "▲ " + str(name)
        put([(x, DCY - 3, "middle"), (x, DCY - 17, "middle"), (x + 8, DCY + 11, "start"),
             (x - 8, DCY + 11, "end"), (x, DCY - 31, "middle")], lab, 11.5, f'fill="{scol}"')

    # --- kyvadlo / lihýř pod deskou (u sloupce s krokovým kolem) ---
    esc_col = None
    for c in corder:
        if any(P[g].get("typ") in ("krokove-kolo", "korunove-kolo") for g in col_gears[c]): esc_col = c
    osc = next((p for p in P.values() if p.get("typ") in ("kyvadlo","lihyr","foliot","setrvacka")), None)
    if esc_col and verge_col in cx:              # vřeteno: dřík se dvěma paletami u korunového kola
        cw = next(g for g in col_gears[esc_col] if P[g].get("typ") in ("krokove-kolo", "korunove-kolo"))
        vx, vy = cx[verge_col], gy(cw)
        sg = 1 if vx > cx[esc_col] else -1
        L(f'<line x1="{round(cx[esc_col]+sg*(rad(P[cw])+6),1)}" y1="{vy}" x2="{vx-sg*7}" y2="{vy}" '
          f'stroke="{ACC}" stroke-width="1" stroke-dasharray="2 3"/>')
        gO(vx, vy)
        for dyv in (-9, 9):                      # dvě palety proti zubům korunového kola
            L(f'<path d="M{vx},{vy+dyv} l{-sg*7},{-3 if dyv < 0 else 3}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        L(f'<line x1="{vx}" y1="{vy-16}" x2="{vx}" y2="{vy+16}" stroke="{INK}" stroke-width="1.8"/>')
        gC()
        if WEB:
            L(f'<text x="{vx+gd(8)}" y="{vy+3}" font-size="10" fill="{THIN}">vřeteno</text>')
        else:
            put([(vx + gd(8), vy + 3, "start"), (vx + gd(8), vy + gd(16) + F(10), "start"),
                 (vx + gd(8), vy - gd(16) - 3, "start")], "vřeteno", 10, f'fill="{THIN}"')
    if esc_col and anchor_col in cx:             # kotva na vlastní hřídeli: spoj s krokovým kolem a popisek
        cw = next(g for g in col_gears[esc_col] if P[g].get("typ") in ("krokove-kolo", "korunove-kolo"))
        ax, ay = cx[anchor_col], gy(cw)
        sg = 1 if ax > cx[esc_col] else -1
        L(f'<line x1="{round(cx[esc_col]+sg*(rad(P[cw])+6),1)}" y1="{ay}" x2="{ax-sg*gd(12)}" y2="{ay}" '
          f'stroke="{ACC}" stroke-width="1" stroke-dasharray="2 3"/>')
        gobs.append((ax - gd(11), ay - gd(19), ax + gd(11), ay + 1))
        put([(ax + gd(14), ay + 3, "start"), (ax + gd(8), ay + 4 + F(10), "start"), (ax - gd(8), ay + 4 + F(10), "end")],
            "kotva", 10, f'fill="{THIN}"')
    if osc and esc_col:
        x = cx[esc_col]; by = botPlate           # kyvadlo řídí kotvu; lihýř sedí na vřetenu
        if osc.get("typ") == "kyvadlo": x = cx.get(anchor_col, x)
        else: x = cx.get(verge_col, x)
        if osc.get("typ") in ("kyvadlo",):
            target(osc["id"], x, by+86, 12*G, 12*G)
            target(osc["id"], x, by+37, 4, 37)
            L(f'<line x1="{x}" y1="{by}" x2="{x}" y2="{by+74}" stroke="{INK}" stroke-width="1.3"/>')
            L(f'<circle cx="{x}" cy="{by+86}" r="11" fill="none" stroke="{INK}" stroke-width="1.6"/>')
            L(f'<text x="{x+17}" y="{by+90}" font-size="11" fill="{THIN}">kyvadlo {esc(osc.get("perioda",""))}</text>')
        else:
            target(osc["id"], x, by+30*G, 28*G, 6*G)
            gO(x, by)
            L(f'<line x1="{x-24}" y1="{by+30}" x2="{x+24}" y2="{by+30}" stroke="{INK}" stroke-width="1.6"/>')
            L(f'<line x1="{x}" y1="{by}" x2="{x}" y2="{by+30}" stroke="{INK}" stroke-width="1.3"/>')
            for dx in (-24, 24):
                L(f'<rect x="{x+dx-4}" y="{by+26}" width="8" height="8" fill="{INK}"/>')
            gC()
            L(f'<text x="{x+gd(30)}" y="{by+gd(34)}" font-size="11" fill="{THIN}">lihýř</text>')

    # --- pohon (závaží / pero) ---
    for v in vazby:                              # vačka → páka a podobně: pohání, ale není to ručka
        e, d = v.get("z"), v.get("do")
        if v.get("typ") != "pohani" or P.get(d, {}).get("typ") not in MECH_ROW: continue
        if e not in row or d not in row or gx(e) is None or gx(d) is None: continue
        sg = 1 if gx(d) >= gx(e) else -1
        (xa, ya), (xb, yb) = (gx(e) + sg * gd(16), gy(e)), (gx(d) - sg * gd(17), gy(d) + gd(5))
        L(f'<line x1="{round(xa,1)}" y1="{ya}" x2="{round(xb,1)}" y2="{yb}" stroke="{OUT}" stroke-width="1.2" marker-end="url(#ar)"/>')

    def winding(x, col, drum=None):
        """Natahování na hnací hřídeli, jen když ho model uvádí: čtyřhran + rohatka se západkou
        a podle modelu klika nebo klíček. Prvek natahování bez hřídele patří k bubnu téhož ústrojí."""
        on_col = [P[e] for a in col_arbors[col] for e in B["arbor_elems"][a] if e in P]
        if drum:
            on_col += [p for e, p in P.items() if e not in arbor_of and p.get("ustroji") == drum.get("ustroji")]
        wind = next((p for p in on_col
                     if p.get("typ") in ("klika", "klicek", "natahovaci-ctyrhran", "natahovani")), None)
        if not wind:
            return
        sqy = TOP_PLATE + 20
        for part in on_col:
            if part.get("typ") in ("natahovaci-ctyrhran", "natahovani"):
                target(part["id"], x, sqy, 6, 6)
            elif part.get("typ") == "klika":
                target(part["id"], x+16, sqy, 12, 4)
                target(part["id"], x+26, sqy-10, 4, 12)
        L(f'<rect x="{x-4}" y="{sqy-4}" width="8" height="8" fill="none" stroke="{DRV}" '
          f'stroke-width="1.2" transform="rotate(45 {x} {sqy})"/>')                       # čtyřhran
        by_key = (any(p.get("typ") == "klicek" for p in P.values())
                  and not any(p.get("typ") == "klika" for p in on_col))
        if by_key:                                                                         # klíček (dřík + očko)
            for part in P.values():
                if part.get("typ") == "klicek" and part.get("ustroji") == wind.get("ustroji"):
                    target(part["id"], x+15, sqy, 14, 8)
            L(f'<line x1="{x}" y1="{sqy}" x2="{x+17}" y2="{sqy}" stroke="{DRV}" stroke-width="1.6"/>')
            L(f'<ellipse cx="{x+23}" cy="{sqy}" rx="6" ry="8" fill="none" stroke="{DRV}" stroke-width="1.5"/>')
        elif any(p.get("typ") == "klika" for p in on_col):                                 # klika (rameno + držadlo)
            L(f'<path d="M{x},{sqy} h26 v-20" fill="none" stroke="{DRV}" stroke-width="1.6"/>')
            L(f'<circle cx="{x+26}" cy="{sqy-20}" r="2.8" fill="{DRV}"/>')                 # rukojeť
        ry = sqy + 19                                                                      # rohatka + západka
        L(f'<circle cx="{x}" cy="{ry}" r="6.5" fill="none" stroke="{DRV}" stroke-width="1.1"/>')
        L(f'<path d="M{x-6},{ry-3} l2,-4 l2,4 l2,-4 l2,4 l2,-4" fill="none" stroke="{DRV}" stroke-width="0.9"/>')
        L(f'<circle cx="{x+12}" cy="{ry-9}" r="1.5" fill="{DRV}"/>')
        L(f'<path d="M{x+12},{ry-9} l-7,7" fill="none" stroke="{DRV}" stroke-width="1.2"/>')  # západka
        wlab = esc(wind["pozn"]) if (wind and wind.get("pozn")) else ("natahování klíčkem" if by_key else "natahování")
        boxes.append((x - 8, sqy - 24, x + 30, sqy + 28))                  # značka natahování
        L(f'<text x="{x+34}" y="{sqy+3}" font-size="9" fill="{DRV}">{wlab}</text>')    # popisek v ose čtyřhranu
        boxes.append(tbox(x + 34, sqy + 3, wlab, 9))

    # pohon perem: pérovník / pero / šnek (závitek) na hnací hřídeli, žádné závaží
    barrel_cols, pero_cols, fusee_cols = {}, {}, {}
    for v in spring_vs:
        z, d = v.get("z"), v.get("do")
        for e in (z, d):
            c = B["col_of"](e)
            if c not in cx: continue
            if ptyp(e) in FUSEE_T: fusee_cols[c] = P[e]
            elif ptyp(e) == "perovnik": barrel_cols[c] = P[e]
            elif ptyp(e) == "pero": pero_cols[c] = P[e]
        cd_ = B["col_of"](d)                    # pero/pérovník mimo hřídel pohání prvek na hřídeli
        if (ptyp(z) in ("pero", "perovnik") and B["col_of"](z) not in cx
                and cd_ in cx and ptyp(d) not in SPRING_T):
            (barrel_cols if ptyp(z) == "perovnik" else pero_cols).setdefault(cd_, P[z])
    spring_drawn = bool(barrel_cols or pero_cols or fusee_cols)
    spring_ids = {id(v) for v in spring_vs} if spring_drawn else set()
    dy = botPlate - 40
    for c, p in barrel_cols.items():            # pérovník: kružnice se spirálou péra
        x = cx[c]
        gO(x, dy)
        L(f'<circle cx="{x}" cy="{dy}" r="15" fill="{PAPER}" stroke="{DRV}" stroke-width="1.6"/>')
        L(spiral(x, dy, 2, 12, 2.2, clr=DRV, w=1.0))
        gC()
        dnum = (f"{p['vnejsi_prumer']:g}".replace(".", ",") + " mm") if p.get("vnejsi_prumer") else None
        lab = "pérovník" + (f" ⌀{p.get('prumer') or dnum}" if (p.get("prumer") or dnum) else "")
        extra_pos[p["id"]] = (x, dy)
        gobs.append((x - gd(17), dy - gd(17), x + gd(17), dy + gd(17)))
        if WEB:
            L(f'<text x="{x+20}" y="{dy-7}" font-size="9.5" fill="{DRV}">{esc(lab)}</text>')
            boxes.append(tbox(x + 20, dy - 7, lab, 9.5))
        else:                                    # větší písmo: popisek nad pérovník, ať se nekryje se šnekem
            put([(x - gd(17), dy - gd(17) - 6, "start"), (x + gd(20), dy - gd(7), "start"),
                 (x, dy + gd(17) + F(9.5), "middle")], lab, 9.5, f'fill="{DRV}"')
    for c, p in pero_cols.items():              # pero bez pérovníku: jen spirála
        if c in barrel_cols: continue
        x = cx[c]
        target(p["id"], x, dy, 15, 15)
        L(spiral(x, dy, 1, 15, 2.6, clr=DRV, w=1.2))
        L(f'<text x="{x+20}" y="{dy-7}" font-size="9.5" fill="{DRV}">pero</text>')
    for c, p in fusee_cols.items():             # šnek (závitek): kužel se šroubovicí
        x = cx[c]
        gO(x, dy)
        L(f'<path d="M{x-12},{dy+14} L{x-7},{dy-14} L{x+7},{dy-14} L{x+12},{dy+14} z" '
          f'fill="{PAPER}" stroke="{DRV}" stroke-width="1.6"/>')
        for i in range(5):
            yy = dy - 11 + i * 6
            L(f'<line x1="{round(x-9+i*0.7,1)}" y1="{yy}" x2="{round(x+9-i*0.7,1)}" y2="{yy+3}" '
              f'stroke="{DRV}" stroke-width="0.7"/>')
        gC()
        L(f'<text x="{x+gd(17)}" y="{dy+3}" font-size="9.5" fill="{DRV}">šnek (závitek)</text>')
        boxes.append(tbox(x + gd(17), dy + 3, "šnek (závitek)", 9.5))
        gobs.append((x - gd(13), dy - gd(15), x + gd(13), dy + gd(15)))
        extra_pos[p["id"]] = (x, dy)
    for ident, (px, py) in extra_pos.items():
        target(ident, px, py, 15*G, 15*G)
    for v in spring_vs:                         # struna / řetízek z pérovníku na šnek
        cz, cd_ = B["col_of"](v.get("z")), B["col_of"](v.get("do"))
        if (ptyp(v.get("z")) == "perovnik" and ptyp(v.get("do")) in FUSEE_T
                and cz in cx and cd_ in cx and cz != cd_):
            sg = 1 if cx[cd_] > cx[cz] else -1
            x1, x2 = cx[cz] + sg * gd(15), cx[cd_] - sg * gd(10)
            L(f'<line x1="{x1}" y1="{dy}" x2="{x2}" y2="{dy}" stroke="{DRV}" stroke-width="1.1"/>')
            ch = P.get(v.get("pres")) or next((p for p in P.values() if p.get("typ") == "retizek-snekovy"), None)
            clab = (ch.get("material") if ch else None) or \
                   ("struna" if ch and ch.get("typ") == "struna-snekova" else "řetízek")
            L(f'<text x="{round((x1+x2)/2,1)}" y="{dy+dF(13, 9)}" font-size="9" fill="{DRV}" '
              f'text-anchor="middle" font-style="italic">{esc(clab)}</text>')
    for c in list(fusee_cols) + [c for c in list(barrel_cols) + list(pero_cols) if c not in fusee_cols]:
        winding(cx[c], c)

    box_done = False
    weighted = set()                             # závaží → buben → kolo: jeden pohon, ne dva přes sebe
    for v in vazby:
        if v.get("typ") != "pohon" or id(v) in spring_ids: continue
        anchor = next((e for e in (v.get("do"), v.get("z"))
                       if e and B["col_of"](e) in cx), None)
        if anchor and newer(B["doc"]):
            if B["col_of"](anchor) in weighted: continue
            weighted.add(B["col_of"](anchor))
        if anchor:
            col = B["col_of"](anchor); x = cx[col]
            # lanový buben na téže hřídeli (souosý s hnacím kolem)?
            drum = next((P[e] for a in col_arbors[col] for e in B["arbor_elems"][a]
                         if P.get(e, {}).get("typ") == "buben"), None)
            rope_top, wx = botPlate, x
            if drum:
                dy = botPlate - 40
                digits = "".join(ch for ch in str(drum.get("prumer", "")) if ch.isdigit())
                wd = max(18.0, min(46.0, int(digits) * 0.12)) if digits else 26.0
                # válec bubnu (řez) + návin lana (svislé čárky)
                L(f'<rect x="{round(x-wd/2,1)}" y="{dy-9}" width="{round(wd,1)}" height="18" rx="2" '
                  f'fill="none" stroke="{DRV}" stroke-width="1.5"/>')
                target(drum["id"], x, dy, wd/2, 9)
                kk = max(3, int(wd / 4))
                for i in range(1, kk):
                    lx = round(x - wd/2 + i * wd / kk, 1)
                    L(f'<line x1="{lx}" y1="{dy-9}" x2="{lx}" y2="{dy+9}" stroke="{DRV}" stroke-opacity="0.55" stroke-width="0.7"/>')
                lab = "buben"
                if drum.get("prumer"): lab += f" ⌀{drum['prumer']}"
                if drum.get("otacky") is not None: lab += f", {drum['otacky']:g} ot."
                L(f'<text x="{round(x+wd/2+6,1)}" y="{dy+3}" font-size="9.5" fill="{DRV}">{esc(lab)}</text>')
                rope_top, wx = dy + 9, round(x - wd/2, 1)   # lano z okraje bubnu
            # lano dolů k závaží
            L(f'<line x1="{wx}" y1="{rope_top}" x2="{wx}" y2="{botPlate+30}" stroke="{DRV}" stroke-width="1.1"/>')
            for end in (v.get("z"), v.get("do")):
                if P.get(end, {}).get("typ") == "zavazi":
                    target(end, wx, botPlate+30+13*G, 10*G, 13*G)
            gO(wx, botPlate + 30)
            L(f'<path d="M{wx-10},{botPlate+30} h20 l-3,26 h-14 z" fill="none" stroke="{DRV}" stroke-width="1.5"/>')
            for hy in range(36, 54, 5):
                L(f'<line x1="{wx-7}" y1="{botPlate+hy}" x2="{wx+7}" y2="{botPlate+hy}" stroke="{DRV}" stroke-width="0.7"/>')
            gC()
            L(f'<text x="{wx}" y="{botPlate+30+gd(26)+dF(16, 10.5)}" font-size="10.5" fill="{DRV}" text-anchor="middle">závaží</text>')
            # natahování: čtyřhran + klika na natahovacím čepu (vrch hnací hřídele) + rohatka/západka (drží nátah)
            winding(x, col, drum)
        elif newer(B["doc"]) and any(u["id"] == v.get("do") and u.get("typ") == "soukoli-bici"
                                       for u in B["doc"]["stroj"].get("ustroji", [])):
            continue  # An unmodelled striking drive is not a missing going train.
        elif not box_done:
            box_done = True
            x = LEFT - 110
            L(f'<line x1="{x+36}" y1="{Y0+6}" x2="{cx[corder[0]]-14}" y2="{Y0+6}" '
              f'stroke="{DRV}" stroke-width="1" stroke-dasharray="4 3"/>')
            L(f'<rect x="{x-36}" y="{Y0-14}" width="72" height="40" rx="3" fill="none" '
              f'stroke="{DRV}" stroke-width="1.2" stroke-dasharray="4 3"/>')
            if WEB:
                L(f'<text x="{x}" y="{Y0+2}" font-size="9.5" fill="{DRV}" text-anchor="middle">jicí soukolí</text>')
                L(f'<text x="{x}" y="{Y0+16}" font-size="8.5" fill="{THIN}" text-anchor="middle">zuby nedoloženy</text>')
            else:                                # větší písmo: dva řádky, poznámka o zubech odpadá
                for i_, w_ in enumerate(["going train"] if LANG == "en" else ["jicí", "soukolí"]):
                    L(f'<text x="{x}" y="{Y0+4+i_*round(F(9.5)+1,1)}" font-size="9.5" fill="{DRV}" '
                      f'text-anchor="middle">{w_}</text>')

    # --- regulace bití: volné členy (páky) v bočním panelu + hrany spouštění/blokování ---
    REG_CS = {"pocetnik": "početník", "stupnice": "stupnice", "srdcovka": "srdcovka",
              "posuvka": "posůvka", "vypousteci-kolo": "vypouštěcí kolo",
              "vypousteci-paka": "vypouštěcí páka", "zaverna-paka": "závěrná páka",
              "zapadka-pocetniku": "západka početníku", "sberaci-palec": "sběrací palec",
              "kladivko": "kladivo", "cimbal": "cimbál", "zvon": "zvon",
              "zarazka-natahu": "zarážka nátahu"}
    def reg_glyph(t, gx2, gy2):                  # drobný symbol členu regulace
        if t in ("zaverka", "srdcovka", "stupnice"):
            L(f'<circle cx="{gx2}" cy="{gy2}" r="9" fill="none" stroke="{INK}" stroke-width="1.2"/>')
            L(f'<line x1="{gx2}" y1="{gy2-9}" x2="{gx2+2}" y2="{gy2-13}" stroke="{INK}" stroke-width="1"/>')
        elif t == "pocetnik":
            L(f'<circle cx="{gx2-9}" cy="{gy2-7}" r="1.8" fill="{INK}"/>')
            L(f'<path d="M{gx2-9},{gy2-7} Q{gx2},{gy2+2} {gx2+10},{gy2+6}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
        elif t in ("kladivko",):
            L(f'<circle cx="{gx2-9}" cy="{gy2+6}" r="1.6" fill="{INK}"/>')
            L(f'<line x1="{gx2-9}" y1="{gy2+6}" x2="{gx2+7}" y2="{gy2-6}" stroke="{INK}" stroke-width="1.4"/>')
            L(f'<rect x="{gx2+5}" y="{gy2-10}" width="7" height="6" fill="{INK}"/>')
        elif t in ("cimbal", "zvon"):
            L(f'<path d="M{gx2-8},{gy2+6} q0,-14 8,-14 q8,0 8,14 z" fill="none" stroke="{INK}" stroke-width="1.4"/>')
            L(f'<line x1="{gx2-10}" y1="{gy2+6}" x2="{gx2+10}" y2="{gy2+6}" stroke="{INK}" stroke-width="1.2"/>')
        else:                                    # páky (vypouštěcí, závěrná, západka, palec)
            L(f'<circle cx="{gx2-9}" cy="{gy2-6}" r="1.8" fill="{INK}"/>')
            L(f'<path d="M{gx2-9},{gy2-6} L{gx2+9},{gy2+5} M{gx2-9},{gy2-6} L{gx2-5},{gy2+8}" '
              f'fill="none" stroke="{INK}" stroke-width="1.4"/>')

    free = [e for e in P if arbor_of.get(e) is None and P[e].get("typ") in REG_CS]
    fpos = {}

    def onarbor_pos(e):                          # poloha prvku na hřídeli (kolo) nebo bloku
        if e in extra_pos: return extra_pos[e]
        c = B["col_of"](e)
        if c in cx and e in row: return (cx[c], gy(e))
        gg = [g for cc2 in corder for g in col_gears[cc2] if P[g].get("ustroji") == e]
        if gg and B["stacked"]:
            gg.sort(key=lambda g: (row[g], P[g].get("role") != "hlavni"))
        if gg: return (cx[B["col_of"](gg[0])], gy(gg[0]))   # blok → první kolo bloku
        return None

    # in-situ (varianta C): každou páku/vačku umísti přímo k jejímu kolu;
    # kotvu odvodíme ze sousedství přes hrany spouštění/blokování.
    neigh = {e: [] for e in free}
    for v in vazby:
        if v.get("typ") in ("spousteni", "blokuje"):
            z, d = v.get("z"), v.get("do")
            if z in neigh and d != z: neigh[z].append(d)
            if d in neigh and z != d: neigh[d].append(z)
    def free_spot(ap, near=False):
        """Místo pro značku volného členu u jeho kotvy: mimo popisky i kresbu, nejlépe i s místem pro popisek.
        near: zvon / cimbál u kladiva — přímo u hlavy kladiva (vpravo nahoře od jeho značky)."""
        offs = [(12, -34), (-34, -34), (46, -34), (12, 34), (-34, 34), (46, 34), (12, -60), (-34, -60),
                (46, -60), (72, -34), (-60, -34), (72, 34), (-60, 34), (12, 60), (72, 0), (-60, 0)]
        if near:
            offs = [(28, -4), (28, -14), (28, 8), (-30, -4)] + offs
        for wide in (58, 0):
            for dx, dy_ in offs:
                x_, y_ = ap[0] + gd(dx), ap[1] + gd(dy_)
                if not (TOP_PLATE + 14 <= y_ <= botPlate - 10): continue
                gb = (x_ - gd(12), y_ - gd(14), x_ + gd(13) + dF(wide, 9), y_ + gd(10))
                if is_free(gb) and not hit(gb, gobs): return x_, y_
        return ap[0] + 12, ap[1] - 34
    remaining = list(free)
    for _ in range(len(free) + 1):
        for e in list(remaining):
            ap = next((onarbor_pos(n) for n in neigh[e] if onarbor_pos(n)), None)  # kotva na hřídeli má přednost
            near = False
            if not ap:
                ap = next((fpos.get(n) for n in neigh[e] if fpos.get(n)), None)   # jinak k již umístěné páce
                near = P[e].get("typ") in ("zvon", "cimbal") and any(
                    fpos.get(n) and P[n].get("typ") == "kladivko" for n in neigh[e])
            if not ap: continue
            fpos[e] = free_spot(ap, near); remaining.remove(e)
            boxes.append((fpos[e][0] - gd(11), fpos[e][1] - gd(13), fpos[e][0] + gd(12), fpos[e][1] + gd(9)))
    fx = (max(cx.values()) if cx else LEFT) + 70    # zbylé bez kotvy → stoh vpravo
    for i, e in enumerate(remaining):
        fpos[e] = (fx, TOP_PLATE + 30 + i * 40)
        boxes.append((fx - 11, fpos[e][1] - 13, fx + 12, fpos[e][1] + 9))
    for e in free:
        ex2, ey2 = fpos[e]
        gO(ex2, ey2)
        target(e, ex2, ey2-2*G, 11*G, 11*G)
        reg_glyph(P[e].get("typ"), ex2, ey2)
        gC()
    for e in free:
        ex2, ey2 = fpos[e]
        put([(ex2 + gd(15), ey2 - 3, "start"), (ex2 + gd(15), ey2 + dF(9, 9), "start"), (ex2 - gd(14), ey2 - 3, "end"),
             (ex2, ey2 - gd(14) - 3, "middle"), (ex2, ey2 + gd(10) + dF(11, 9), "middle"),
             (ex2 + gd(15), ey2 - dF(15, 9), "start"),
             (ex2 - gd(14), ey2 + dF(9, 9), "end"), (ex2 - gd(14), ey2 - dF(15, 9), "end")],
            REG_CS.get(P[e]["typ"], P[e]["typ"]), 9, f'fill="{INK}"')

    def pos2(e):                                 # poloha prvku: na hřídeli, volný (in-situ), nebo blok
        if e in fpos: return fpos[e]
        return onarbor_pos(e)
    def port(e, out):                            # bod, z něhož člen spouští (out) / kde se ho spouštění dotkne
        q = pos2(e)
        if not q: return None
        t = P.get(e, {}).get("typ")              # spouštět může i celé ústrojí (blok)
        if e in fpos and t == "kladivko":        # kladivo: spouští hlavou, zvedá se za čep (patku)
            return (q[0] + gd(8.5), q[1] - gd(7)) if out else (q[0] - gd(9), q[1] + gd(6))
        if e in fpos and t in ("zvon", "cimbal") and not out:
            return (q[0] - gd(8), q[1] - gd(1))
        if e not in fpos and t == "koliky" and out:   # kolík na kole (kreslený vedle středu hřídele)
            return (q[0] + 9, q[1] + 7)
        return q
    for v in vazby:                              # hrany spouštění (aktuace) a blokování (zámek)
        t = v.get("typ")
        if t not in ("spousteni", "blokuje"): continue
        a, b = pos2(v.get("z")), pos2(v.get("do"))
        if not (a and b): continue
        if t == "spousteni":                     # čárkovaně se šipkou u toho, co se spouští
            a, b = port(v.get("z"), True), port(v.get("do"), False)
            if B["stacked"] and v.get("z") in B["ust_name"] and abs(b[1]-a[1]) > ROWH:
                # Take a release from an assembly between mesh planes.
                lane = a[1] + math.copysign(ROWH/2, b[1]-a[1])
                L(f'<path d="M{a[0]},{a[1]} V{lane} H{b[0]-22} V{b[1]}" fill="none" '
                  f'stroke="{ACC}" stroke-width="1.2" stroke-dasharray="5 3"/>')
                a = (b[0]-22, b[1])
            dx, dy = b[0] - a[0], b[1] - a[1]; dl = math.hypot(dx, dy)
            if dl < 8: continue                  # hlava kladiva u zvonu: dotyk stačí
            ux, uy = dx / dl, dy / dl
            e_ = (b[0] - 5 * ux, b[1] - 5 * uy)
            L(f'<path d="M{round(a[0],1)},{round(a[1],1)} L{round(e_[0],1)},{round(e_[1],1)}" fill="none" stroke="{ACC}" '
              f'stroke-width="1.2" stroke-dasharray="5 3"/>')
            L(f'<path d="M{round(b[0],1)},{round(b[1],1)} L{round(e_[0]-3*uy,1)},{round(e_[1]+3*ux,1)} '
              f'L{round(e_[0]+3*uy,1)},{round(e_[1]-3*ux,1)} z" fill="{ACC}"/>')
        else:                                    # blokuje — čára + značka zámku
            mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
            L(f'<path d="M{a[0]},{a[1]} L{b[0]},{b[1]}" fill="none" stroke="{ACC}" '
              f'stroke-width="1" stroke-dasharray="2 3"/>')
            L(f'<line x1="{mx-5}" y1="{my-4}" x2="{mx+5}" y2="{my+4}" stroke="{ACC}" stroke-width="2"/>')

    # --- hřídel, která prochází deskou na stranu ciferníku: spojnice obou částí ---
    for vc, c0 in split_of.items():
        if vc in cx and c0 in cx:
            xa, xb, yl = cx[c0], cx[vc], botPlate + 58
            clr = aclr.get(carbs[vc][0], THIN) if carbs.get(vc) else THIN
            link = "táž hřídel — prochází deskou k ciferníku"
            if newer(B["doc"]):                  # spojnice jen mezi částmi téže hřídele; jinak mají jen společnou osu
                both = next((a for a in carbs[c0] if a in carbs[vc]), None)
                if both: clr, xa, xb = aclr.get(both, THIN), xa + r_tube.get((c0, both), 0), xb + r_tube.get((vc, both), 0)
                else: clr, link = THIN, T("společná osa, různé hřídele", "common axis, different arbors")
            L(f'<path d="M{xa},{botPlate} V{yl} H{xb} V{botPlate}" fill="none" stroke="{clr}" '
              f'stroke-opacity="0.75" stroke-width="1.1" stroke-dasharray="6 3"/>')
            L(f'<text x="{round((xa+xb)/2,1)}" y="{yl+dF(14, 10)}" font-size="10" fill="{THIN}" text-anchor="middle" '
              f'font-style="italic">{link}</text>')

    # --- legenda: vysvětlivky symbolů + razítko (v prezentaci se vynechávají) ---
    yy = H - 30
    lgx = LEFT + 580                              # doplňky legendy jen tehdy, když je model používá
    if styly.keep("legend"):
        if any(p.get("ulozeni") == "treci" for p in P.values()):
            L(f'<circle cx="{lgx}" cy="{yy-4}" r="3.6" fill="{PAPER}" stroke="{INK}" stroke-width="1.3"/>')
            L(f'<text x="{lgx+10}" y="{yy}" font-size="11" fill="{THIN}">kroužek = kolo drží třením</text>')
            lgx += 190
        if any(v.get("typ") == "zaber" and v.get("druh") == "krokovy" for v in vazby):
            L(f'<line x1="{lgx-6}" y1="{yy-4}" x2="{lgx+18}" y2="{yy-4}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 3"/>')
            L(f'<text x="{lgx+26}" y="{yy}" font-size="11" fill="{THIN}">krokový převod</text>')
        L(f'<rect x="{LEFT}" y="{yy-9}" width="9" height="9" fill="{INK}"/>')
        L(f'<text x="{LEFT+14}" y="{yy}" font-size="11" fill="{THIN}">klíny = kolo spojené se svou dráhou</text>')
        cxl = LEFT + 250
        L(f'<line x1="{cxl}" y1="{yy-11}" x2="{cxl}" y2="{yy+2}" stroke="{THIN}" stroke-width="1.1"/>')        # osa (nejdelší)
        for dxl, dh in ((-3, 3), (3, 3), (-6, 6), (6, 6)):                                                     # kratší trubky
            L(f'<line x1="{cxl+dxl}" y1="{yy-11+dh}" x2="{cxl+dxl}" y2="{yy+2}" stroke="{THIN}" stroke-width="1"/>')
        L(f'<text x="{cxl+14}" y="{yy}" font-size="11" fill="{THIN}">osa (nejdelší) + kratší trubky → ukazatele</text>')
        key = ("barva = jednotlivá dráha (osa/trubka) · délka úsečky v rámu podle roztečného průměru"
               if pitch else "barva = jednotlivá dráha (osa/trubka) · délka úsečky kola ∝ roztečnému průměru (∝ z)")
        L(f'<text x="{LEFT}" y="{H-12}" font-size="10" fill="{THIN}" font-style="italic">{key}</text>')
    if styly.keep("legend"):                     # doplňky 0.3 na vlastním řádku nad legendou
        more = []
        if arms: more.append(T("silný rám = rameno, které unáší hřídele uvnitř; jejich periody platí vůči němu",
                               "heavy frame = arm carrying the arbors inside; their periods are relative to it"))
        if any(p.get("jistota") == "predpoklad" and B["is_gear"](e) for e, p in P.items()):
            more.append(T("(40) = předpokládaný počet zubů", "(40) = assumed tooth count"))
        if more:
            L(f'<text x="{LEFT}" y="{yy-18}" font-size="11" fill="{THIN}">{" · ".join(more)}</text>')
    if styly.keep("stamp"):
        L(f'<text x="{W-30}" y="{H-14}" font-size="10" fill="{THIN}" text-anchor="end" '
          f'font-style="italic">horonotace · vrstva C</text>')
    s += tx                                      # texty navrch
    L('</svg>')
    return "\n".join(s)


def run(src, out):
    B = build(load_model_file(src, cli=__name__ == "__main__"))
    svg = styly.finish(i18n.localize(render(B), LANG))
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    open(out, "w").write(svg)
    nrows = (max(B['row'].values()) + 1) if B['row'] else 0
    print(f"→ {out}  ({len(B['corder'])} sloupců, {nrows} řádků)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:                      # --mesh=1.0 (přímý záběr) … vyšší = volnější
        if a.startswith("--mesh=") or a.startswith("--density="):
            MESH_FACTOR = float(a.split("=", 1)[1])
        if a.startswith("--lang="):
            LANG = a.split("=", 1)[1]
    styly.from_argv(sys.argv[1:], "C")          # --styl=web|tisk|prezentace
    if "--all" in sys.argv:
        for nm in ("praga-orloj", "vezni-pocitadlo", "vezni-jici-bici", "orloj-astrolab"):
            run(f"examples/{nm}.yaml", f"render/{nm}.svg")
    else:
        run(args[0], args[1])

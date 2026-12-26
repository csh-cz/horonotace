#!/usr/bin/env python3
"""Horonotace — vrstva D (pohled na číselník).

Z indikačních prvků modelu (rucka/indikace + jejich ukazuje/druh) složí
SCHEMATICKÝ čelní pohled na ciferník — u astronomických hodin astroláb
(barevné pole den/noc/soumrak, ekliptika se zvěrokruhem, sluneční a měsíční
ručka s fází) a samostatné kalendárium. Polohy ručiček jsou ilustrativní.

Usage:  python3 tools/render_dial.py examples/praga-orloj.yaml render/praga-orloj-cifernik.svg
"""
import sys, os, math, html, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yaml_merge import load_model_file
import i18n
import styly

LANG = "cs"

PAPER, INK, THIN = styly.PAPER, styly.INK, styly.THIN   # základní paleta (styl web)
GOLD = "#b0863a"; GOLD2 = "#7d5e26"
DAY = "#bcd3e2"; NIGHT = "#27384f"; DUSK = "#d2853a"
SUN = "#d8a32e"; MOON = "#d7d9d4"
ZOD = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]
ROM = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
MES = ["led", "úno", "bře", "dub", "kvě", "čvn", "čvc", "srp", "zář", "říj", "lis", "pro"]


def esc(s): return html.escape(str(s), quote=True)


def pol(cx, cy, r, deg):                     # 0° = nahoru, po směru hodin
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def indicators(doc):
    out = []
    for p in doc["stroj"].get("prvky", []):
        if p.get("typ") in ("rucka", "indikace"):
            out.append((p.get("ukazuje") or p.get("druh") or p["id"], p.get("druh", "")))
    return out


def celestial_hands(names):
    words = " ".join(n.lower() for n, _ in names)
    sun = "slun" in words or "sun" in words.split()
    moon = any(term in words for term in ("měs", "mesic", "luna", "moon"))
    return sun, moon


def hand_region(links, pid, cx, cy, angle, start, end):
    if links is not None and pid and end > start:
        x, y = pol(cx, cy, (start + end)/2, angle)
        links.append(dict(id=pid, x=x, y=y, rx=(end-start)/2, ry=5, angle=angle-90))


def astrolabe(cx, cy, R, names, links=None, parts=()):
    """Astroláb jako STEREOGRAFICKÁ PROJEKCE ZE SEVERNÍHO PÓLU (pražský orloj).

    Na rozdíl od běžného evropského astrolábu (projekce z jižního pólu) je orloj
    promítán ze severního nebeského pólu na rovinu rovníku. Důsledek:
      poloměr kružnice deklinace δ:  r(δ) = r_E·tan(45°+δ/2)
      → obratník Raka je VNĚJŠÍ (největší), Kozoroha VNITŘNÍ; střed = jižní pól.
    Ekliptika = excentrická kružnice tečná k oběma obratníkům (Rak nahoře, vnější);
    horizont a soumrak (−18°) = excentrické kružnice pro šířku Prahy. Den je vnější
    pole (kolem zenitu), noc středová (kolem nadiru / jižního pólu).
    """
    EPS = math.radians(23.44)              # sklon ekliptiky
    PHI = math.radians(50.087)             # zeměpisná šířka Prahy
    s = []
    double_hours = any(kind == "staroceske-hodiny" for _, kind in names)
    inset = 10 if double_hours else 0
    rOut = R - 34 - inset                          # vnější obratník = obratník RAKA
    rE = rOut / math.tan(math.pi / 4 + EPS / 2)   # poloměr rovníku = měřítko projekce

    def rdel(d):                           # stereografický poloměr deklinace d — projekce ze SEV. pólu
        return rE * math.tan(math.pi / 4 + d / 2)

    rCan, rEq, rCap = rdel(EPS), rdel(0.0), rdel(-EPS)   # Rak (vnější), rovník, Kozoroh (vnitřní)
    k = (rCan ** 2 - rE ** 2) / (2 * rCan)        # excentricita ekliptiky (math: +y nahoru)
    eclY, Recl = cy - k, math.hypot(rE, k)        # SVG střed a poloměr ekliptiky (Rak nahoře)

    def alm(alt):                          # almukantarát výšky alt → (excentricita_math, poloměr)
        dS = PHI + alt - math.pi / 2       # jižní průsečík poledníku (deklinace)
        dN = math.pi / 2 - PHI + alt       # severní průsečík
        rS, rN = rdel(dS), rdel(dN)
        return (rS - rN) / 2.0, (rS + rN) / 2.0

    hC, hR = alm(0.0)                       # horizont (výška 0°)
    tC, tR = alm(math.radians(-18))        # astronomický soumrak (−18°)
    horY, twiY = cy - hC, cy - tC          # SVG středy (math +y nahoru → SVG nahoru); zde pod středem

    def eclpt(lon):                        # projekce bodu ekliptiky délky lon (°) → SVG (x,y)
        L = math.radians(lon)
        dec = math.asin(math.sin(EPS) * math.sin(L))
        ra = math.atan2(math.cos(EPS) * math.sin(L), math.cos(L))
        r = rdel(dec)
        return cx + r * math.cos(ra), cy - r * math.sin(ra)

    # --- pole den / soumrak / noc: den = VNĚ horizontu (zenit), noc = uvnitř soumraku (nadir) ---
    s.append(f'<clipPath id="disk"><circle cx="{cx}" cy="{cy}" r="{rCan:.1f}"/></clipPath>')
    s.append(f'<g clip-path="url(#disk)">')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{rCan:.1f}" fill="{DAY}"/>')                    # den (vně horizontu)
    s.append(f'<circle cx="{cx}" cy="{horY:.1f}" r="{hR:.1f}" fill="{DUSK}" opacity="0.92"/>')  # soumrak (uvnitř horizontu)
    s.append(f'<circle cx="{cx}" cy="{twiY:.1f}" r="{tR:.1f}" fill="{NIGHT}"/>')              # noc (uvnitř kruž. −18°)
    # obrysy: obratníky + rovník (soustředné kolem pólu), horizont + soumrak (excentrické)
    for rr, w in ((rCap, 0.8), (rEq, 1.0), (rCan, 1.2)):
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{GOLD}" stroke-opacity="0.55" stroke-width="{w}"/>')
    s.append(f'<circle cx="{cx}" cy="{horY:.1f}" r="{hR:.1f}" fill="none" stroke="{GOLD}" stroke-width="1.5"/>')      # horizont
    s.append(f'<circle cx="{cx}" cy="{twiY:.1f}" r="{tR:.1f}" fill="none" stroke="{GOLD}" stroke-opacity="0.7" stroke-width="1" stroke-dasharray="4 3"/>')  # soumrak
    s.append('</g>')
    # popisy pole (ortus vlevo, occasus vpravo — na průsečíku horizontu s rovníkem)
    s.append(f'<text x="{cx-rEq+4:.0f}" y="{cy-6}" font-size="9.5" fill="{GOLD}" font-style="italic">ortus</text>')
    s.append(f'<text x="{cx+rEq-4:.0f}" y="{cy-6}" font-size="9.5" fill="{GOLD}" text-anchor="end" font-style="italic">occasus</text>')
    s.append(f'<text x="{cx}" y="{cy-rCan*0.55:.0f}" font-size="9.5" fill="{GOLD2}" text-anchor="middle" font-style="italic">dies (den)</text>')
    # soumrak: popisek do pásu mezi kružnicí soumraku a horizontem (vlevo); noc: pod pás zvěrokruhu
    xh = math.sqrt(max(hR ** 2 - (twiY - horY) ** 2, 0.0))
    s.append(f'<text x="{cx-(tR+min(xh, rCan))/2:.0f}" y="{twiY+3:.0f}" font-size="9" fill="#5a3410" text-anchor="middle" font-style="italic">crepusculum</text>')
    s.append(f'<text x="{cx}" y="{twiY+tR*0.55:.0f}" font-size="9.5" fill="#9fb0c4" text-anchor="middle" font-style="italic">nox</text>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="1.8" fill="{GOLD2}"/>')   # střed = jižní pól (osa rotace réteu)

    if double_hours:
        # Fixed Earth behind the hands, using the same orthographic projection as the 3D dial.
        radius = rCan * 240 / 1130
        s.append('<g id="earth" stroke="#f9c966" stroke-width="0.55" fill="none">')
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{radius:.1f}" fill="#25688b"/>')

        def grid(points):
            path = []
            command = "M"
            for lon, lat in points:
                lon, lat = math.radians(lon), math.radians(lat)
                z = math.cos(lat) * math.cos(lon)
                if math.sin(PHI)*math.sin(lat) + math.cos(PHI)*z < 0:
                    command = "M"
                    continue
                x = cx + radius * math.cos(lat) * math.sin(lon)
                y = cy - radius * (math.cos(PHI)*math.sin(lat) - math.sin(PHI)*z)
                path.append(f"{command}{x:.1f},{y:.1f}")
                command = "L"
            if path:
                s.append(f'<path d="{" ".join(path)}"/>')

        for lon in range(-180, 180, 18):
            grid((lon, lat) for lat in range(-90, 91, 4))
        for lat in range(-72, 73, 18):
            grid((lon, lat) for lon in range(-180, 181, 4))
        s.append('</g>')

    if links is not None:
        for p in parts:
            if p.get("druh") == "zverokruh":
                links.append(dict(id=p["id"], x=cx, y=eclY, rx=Recl+6, inner=Recl-6))
            if p.get("druh") == "staroceske-hodiny":
                links.append(dict(id=p["id"], x=cx, y=cy, rx=R+7, inner=R-7))
    # --- ekliptika (zvěrokruh): excentrická kružnice, znamení v projekci ---
    s.append(f'<circle cx="{cx}" cy="{eclY:.1f}" r="{Recl:.1f}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-opacity="0.9"/>')
    s.append(f'<circle cx="{cx}" cy="{eclY:.1f}" r="{Recl+5:.1f}" fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')
    s.append(f'<circle cx="{cx}" cy="{eclY:.1f}" r="{Recl-5:.1f}" fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')
    for i, z in enumerate(ZOD):
        if double_hours:
            z += "\ufe0e"  # Prefer monochrome zodiac symbols to emoji on the painted dial.
        px, py = eclpt(i * 30)             # hranice znamení (stejné délkové úseky → nestejné na kružnici)
        ddx, ddy = px - cx, py - eclY
        dd = math.hypot(ddx, ddy) or 1
        s.append(f'<line x1="{px-ddx/dd*6:.1f}" y1="{py-ddy/dd*6:.1f}" x2="{px+ddx/dd*6:.1f}" y2="{py+ddy/dd*6:.1f}" stroke="{GOLD2}" stroke-width="0.7"/>')
        gx, gy = eclpt(i * 30 + 15)        # glyf doprostřed úseku
        s.append(f'<text x="{gx:.1f}" y="{gy+4:.1f}" font-size="11" fill="{GOLD2}" text-anchor="middle">{z}</text>')

    # --- prstenec římských (německých) hodin ---
    hours = ROM * 2 if double_hours else ROM
    for i, n in enumerate(hours):
        tx, ty = pol(cx, cy, R - 18 - inset, i * 360 / len(hours))
        s.append(f'<text x="{tx:.1f}" y="{ty+4:.1f}" font-size="12" fill="{INK}" text-anchor="middle">{n}</text>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R-8}" fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')

    # --- vnější prstenec staročeského času (24 dílků, otočný) ---
    if double_hours:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{NIGHT}" stroke-width="14"/>')
        for i in range(24):
            tx, ty = pol(cx, cy, R, i * 15)
            s.append(f'<text x="{tx:.1f}" y="{ty+3.5:.1f}" font-size="10" fill="#f9c966" '
                     f'text-anchor="middle">{(i-6) % 24 or 24}</text>')
    else:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GOLD}" stroke-width="9" stroke-opacity="0.85"/>')
        for i in range(24):
            x1, y1 = pol(cx, cy, R - 4, i * 15); x2, y2 = pol(cx, cy, R + 4, i * 15)
            s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PAPER}" stroke-width="1.1"/>')
    if any("staro" in n.lower() or "old bohemian" in n.lower() for n, _ in names):
        s.append(f'<text x="{cx}" y="{cy-R-(11 if double_hours else 8)}" font-size="10" fill="{GOLD2}" text-anchor="middle" font-style="italic">staročeský čas (otočný prsten)</text>')

    # --- ručky (poloha na ekliptice = stereografická projekce délky) ---
    reach = rOut + 5 if double_hours else R - 6
    def hand(lon, color, lab, kind=None):
        px, py = eclpt(lon)
        dx, dy = px - cx, py - cy
        d = math.hypot(dx, dy) or 1
        ex, ey = cx + dx / d * reach, cy + dy / d * reach
        for p in parts:
            if p.get("typ") == "rucka":
                sun, moon = celestial_hands([(p.get("ukazuje") or p["id"], "")])
                if (sun if kind == "sun" else moon):
                    hand_region(links, p["id"], cx, cy, math.degrees(math.atan2(dx, -dy)), 0, reach)
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" stroke-width="2.2"/>')
        if kind == "sun":
            s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="{SUN}" stroke="{GOLD2}"/>')
            for kk in range(8):
                rx1, ry1 = pol(px, py, 8, kk * 45); rx2, ry2 = pol(px, py, 12, kk * 45)
                s.append(f'<line x1="{rx1:.1f}" y1="{ry1:.1f}" x2="{rx2:.1f}" y2="{ry2:.1f}" stroke="{SUN}" stroke-width="1.2"/>')
        elif kind == "moon":
            s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7.5" fill="{MOON}" stroke="{GOLD2}"/>')
            s.append(f'<path d="M{px:.1f},{py-7.5:.1f} A7.5 7.5 0 0 0 {px:.1f},{py+7.5:.1f} Z" fill="{INK}"/>')
        lx, ly = cx + dx / d * (R + 14), cy + dy / d * (R + 14)
        anc = "start" if dx >= 0 else "end"
        s.append(f'<text x="{lx:.1f}" y="{ly+3:.1f}" font-size="11" fill="{color}" text-anchor="{anc}">{esc(lab)}</text>')

    sun, moon = celestial_hands(names)
    if sun: hand(48, "#b8801f", "Slunce", kind="sun")                # ~začátek května (ilustrativně)
    if moon: hand(232, GOLD2, "Měsíc", kind="moon")
    # hvězdná ručka s jarním bodem (počátek ekliptiky, λ=0 → rovník vlevo/vpravo)
    sx, sy = eclpt(0.0)
    dxh, dyh = sx - cx, sy - cy; dh = math.hypot(dxh, dyh) or 1
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+dxh/dh*reach:.1f}" y2="{cy+dyh/dh*reach:.1f}" stroke="{GOLD2}" stroke-width="1.6"/>')
    # popisek uvnitř prstence pod ručkou (vně by se kryl s číslicí a se sousedním kalendáriem)
    s.append(f'<text x="{cx+dxh/dh*(rOut-2):.1f}" y="{cy+dyh/dh*(rOut-2)+13:.1f}" font-size="10" fill="{INK}" '
             f'text-anchor="{"end" if dxh >= 0 else "start"}" font-style="italic">jarní bod</text>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{GOLD2}"/>')
    return s


def calendar(cx, cy, R, names):
    s = []
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GOLD}" stroke-width="8" stroke-opacity="0.85"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R-12}" fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')
    for i in range(12):                        # měsíce
        x1, y1 = pol(cx, cy, R-12, i*30); x2, y2 = pol(cx, cy, R, i*30)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD2}" stroke-width="0.8"/>')
        tx, ty = pol(cx, cy, R-24, i*30 + 15)
        s.append(f'<text x="{tx:.1f}" y="{ty+4:.1f}" font-size="10" fill="{INK}" text-anchor="middle">{MES[i]}</text>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R-44}" fill="none" stroke="{GOLD2}" stroke-width="0.7"/>')  # prstenec medailonů
    for i in range(12):
        x1, y1 = pol(cx, cy, R-44, i*30); x2, y2 = pol(cx, cy, R-50, i*30)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD2}" stroke-width="0.6"/>')
    # středový medailon (znak Starého Města — schematicky)
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="{PAPER}" stroke="{GOLD2}" stroke-width="1"/>')
    s.append(f'<path d="M{cx-14},{cy-12} h28 v14 q0,12 -14,18 q-14,-6 -14,-18 z" fill="none" stroke="{GOLD2}" stroke-width="1.2"/>')
    s.append(f'<rect x="{cx-5}" y="{cy-8}" width="10" height="14" fill="none" stroke="{GOLD2}" stroke-width="1"/>')
    # pevný index nahoře (kde se čte datum)
    s.append(f'<path d="M{cx-6},{cy-R-6} h12 l-6,12 z" fill="{DUSK}" stroke="{GOLD2}" stroke-width="0.8"/>')
    s.append(f'<text x="{cx}" y="{cy+R+22}" font-size="11" fill="{THIN}" text-anchor="middle" font-style="italic">kalendárium — 365 dílů, deska J. Mánes</text>')
    return s


def roman(n):
    out = ""
    for v, sym in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += sym; n -= v
    return out


def concentric(cx, cy, R, names, links=None, parts=()):
    """Imaginární italský koncentrický číselník: tři soustředné stupnice —
    vnější 24 italských hodin (od západu Slunce), střední 12 „francouzských" hodin,
    vnitřní minutová; jedna dlouhá ruka italských hodin + minutová."""
    s = []
    # vnější prstenec — 24 italských hodin (I…XXIV)
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GOLD}" stroke-width="8" stroke-opacity="0.85"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R-16}" fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')
    for i in range(24):
        a = i * 15
        x1, y1 = pol(cx, cy, R - 4, a); x2, y2 = pol(cx, cy, R + 4, a)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PAPER}" stroke-width="1.1"/>')
        tx, ty = pol(cx, cy, R - 26, a)
        s.append(f'<text x="{tx:.1f}" y="{ty+4:.1f}" font-size="10.5" fill="{INK}" text-anchor="middle">{roman(i+1)}</text>')
    # střední prstenec — 12 hodin (ore francesi)
    R2 = R - 50
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R2}" fill="none" stroke="{GOLD2}" stroke-width="1"/>')
    for i in range(12):
        a = i * 30
        tx, ty = pol(cx, cy, R2 - 16, a)
        s.append(f'<text x="{tx:.1f}" y="{ty+4:.1f}" font-size="11" fill="{GOLD2}" text-anchor="middle">{ROM[i]}</text>')
    # vnitřní prstenec — minuty (60)
    R3 = R - 92
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R3}" fill="none" stroke="{GOLD2}" stroke-width="0.7"/>')
    for i in range(60):
        x1, y1 = pol(cx, cy, R3, i * 6); x2, y2 = pol(cx, cy, R3 - (6 if i % 5 == 0 else 3), i * 6)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD2}" stroke-width="0.8"/>')
    # ruky: dlouhá italská (24 h) + minutová
    def hand(deg, ln, w, color, term):
        for p in parts:
            if p.get("typ") == "rucka" and term in str(p.get("ukazuje", "")).lower():
                hand_region(links, p["id"], cx, cy, deg, 0, ln)
        x2, y2 = pol(cx, cy, ln, deg)
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"/>')
    hand(15 * 16 + 7, R - 18, 2.6, "#8a3a2a", "ital")     # italská ruka → ~16. hodina
    hand(42 * 6, R3 - 6, 1.8, INK, "minut")                # minutová → ~42. min
    s.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{GOLD2}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="2.4" fill="{PAPER}"/>')
    # popisky stupnic
    if styly.keep("note"):                       # popisek prstence (prezentace vynechá, kryl by se s kruhem)
        s.append(f'<text x="{cx}" y="{cy+R2-2:.0f}" font-size="9" fill="{GOLD2}" text-anchor="middle" font-style="italic">ore francesi (12 h)</text>')
    s.append(f'<text x="{cx}" y="{cy+R+20}" font-size="11" fill="{THIN}" text-anchor="middle" font-style="italic">koncentrický číselník (imaginární italský stroj)</text>')
    return s


SIGNS = ["beran", "byk", "blizenci", "rak", "lev", "panna",
         "vahy", "stir", "strelec", "kozoroh", "vodnar", "ryby"]
SIGN_CS = ["Beran", "Býk", "Blíženci", "Rak", "Lev", "Panna",
           "Váhy", "Štír", "Střelec", "Kozoroh", "Vodnář", "Ryby"]
SIGN_EN = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
           "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
DEMO_ANGLES = [182.0, 62.0, 305.0, 130.0, 250.0, 20.0]   # ukázkové polohy nosičů (° od vrchu, po směru)
DEMO_TURN = 37.5                                         # ukázkové pootočení ručně stavěných prstenců
LUNATION = 29.5


def T(cs, en):
    """Popisek šablony prstenců — česky, nebo rovnou anglicky (--lang=en)."""
    return en if LANG == "en" else cs


def dial_def(doc):
    """Šablona, kterou VÝSLOVNĚ určuje model: (sablona, prvek ciferníku) nebo (None, None)."""
    for p in doc["stroj"].get("prvky", []):
        if p.get("typ") == "cifernik" and (p.get("sablona") or p.get("prstence")):
            return (p.get("sablona") or "prstence"), p
    return None, None


def rings(doc, cif, cx, cy, R, lx, links=None):
    """Ciferník z prstenců podle pole `prstence` (od okraje ke středu).

    Nic se neodhaduje z názvů indikací: každý prstenec nese svůj druh, průměry, pohyb
    a nosič. Polohy poháněných kotoučů a natočení ručně stavěných prstenců jsou ukázkové.
    """
    P = {p["id"]: p for p in doc["stroj"].get("prvky", [])}
    items = cif.get("prstence", [])
    s = []
    dmax = max([float(it.get("vnejsi", 0)) for it in items]
               + [2 * float(it.get("delka", 0)) for it in items] + [1.0])
    k = R / (dmax / 2)

    def rpx(d): return float(d) / 2 * k
    def name(pid):
        p = P.get(pid, {})
        n = p.get("ukazuje") or p.get("druh") or pid or ""
        return i18n.TR.get(n, n) if LANG == "en" else n
    def fnum(v):
        t = f"{float(v):g}"
        return t if LANG == "en" else t.replace(".", ",")

    ang = {}                                         # ukázkový úhel každého nosiče
    for it in items:
        n = it.get("nosic")
        if n and n not in ang:
            ang[n] = DEMO_ANGLES[len(ang) % len(DEMO_ANGLES)]

    free = [it["prvek"] for it in items if it.get("druh") in ("rucka", "ukazatel")
            and it.get("prvek") and not it.get("nosic") and it["prvek"] not in ang]
    for q, n in enumerate(free[1:], 1):              # další ručky bez nosiče: vějířem, ať se nekryjí s první
        ang[n] = 28.0 * q
    zod = next((it for it in items if it.get("druh") == "zverokruh"), {})
    ztop = SIGNS.index(zod["nahore"]) if zod.get("nahore") in SIGNS else 0
    zdir = -1 if zod.get("smer") == "proti-smeru" else 1
    def zang(sign_i, deg=0.0):                       # úhel bodu zvěrokruhu (znamení, stupeň v něm)
        return (((sign_i - ztop) % 12) * 30 + deg) * zdir

    # Eccentric circles: (radius, shift of the centre from the axis, its direction on the dial).
    def outline(it):
        e = rpx(2 * it.get("vystrednost", 0))
        on_zodiac = it is zod or (zod and it.get("nosic") == zod.get("nosic"))
        deg = float(it.get("vystrednost_uhel", 0))
        base = zang(0) + deg * zdir if on_zodiac else ang.get(it.get("nosic"), 0.0) + deg
        return rpx(it["vnejsi"]), e, base

    def inner_outline(i, ri):                        # an adjoining ring shares its outer circle
        for j in items[i + 1:]:
            if j.get("vnejsi") and abs(rpx(j["vnejsi"]) - ri) < 0.05:
                return outline(j)
        return ri, *(outline(items[i])[1:] if items[i].get("vnejsi") else (0.0, 0.0))

    def reach(circle, a):                            # distance from the axis to the circle in direction a
        r_, e, a0 = circle
        if not e:
            return r_
        t = math.radians(a - a0)
        return e * math.cos(t) + math.sqrt(r_ * r_ - (e * math.sin(t)) ** 2)

    def ring(ro, ri, fill="none", op=1.0, circles=()):
        if any(c[1] for c in circles):
            for r_, e, a0 in circles:
                if r_ > 0:
                    x, y = pol(cx, cy, e, a0)
                    over.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r_:.1f}" fill="none" stroke="{GOLD2}" stroke-width="0.9"/>')
            return
        if fill != "none":
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{ro:.1f}" fill="{fill}" fill-opacity="{op}"/>')
            if ri > 0:
                s.append(f'<circle cx="{cx}" cy="{cy}" r="{ri:.1f}" fill="{PAPER}"/>')
        for r_ in (ro, ri):
            if r_ > 0:                               # obvod prstence zůstává nad podkladem popisků
                over.append(f'<circle cx="{cx}" cy="{cy}" r="{r_:.1f}" fill="none" stroke="{GOLD2}" stroke-width="0.9"/>')

    def tick(a, r1, r2, w=0.7, clr=GOLD2):
        x1, y1 = pol(cx, cy, r1, a); x2, y2 = pol(cx, cy, r2, a)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{clr}" stroke-width="{w}"/>')

    labs = []                                        # popisky prstenců: kreslí se až po čarách prstenců
    over = []                                        # obvody prstenců a značky: navrch přes podklad popisků
    disc = re.compile(rf'<circle cx="{cx}" cy="{cy}" r="([\d.]+)" fill="(#[0-9a-fA-F]+)"'
                      r'(?: fill-opacity="([\d.]+)")?')

    def ground(r_):
        """Plochy pod poloměrem r_ (od spodu): [(barva, krytí)…] podle dosud nakreslených kotoučů."""
        lay = [(PAPER, 1.0)]
        for el in s:
            m = disc.match(el)
            if m and float(m.group(1)) >= r_:
                op = float(m.group(3)) if m.group(3) else 1.0
                lay = [(m.group(2), op)] if op >= 1.0 else lay + [(m.group(2), op)]
        return lay

    def flush():                                     # popisky navrch přes čáry, ale pod ručky
        s.extend(labs); s.extend(over); labs.clear(); over.clear()

    def label(a, r_, txt, size, clr=INK, along=False, font=None):
        x, y = pol(cx, cy, r_, a)
        if font:                                     # značky znamení: textový (ne emoji) řez písma, bez podkladu
            labs.append(f'<text x="{x:.1f}" y="{y + size * 0.36:.1f}" font-size="{size}" fill="{clr}" '
                        f'text-anchor="middle" font-family="{font}">{esc(txt)}</text>')
            return
        if along:                                    # text po obvodu (čitelný i v dolní polovině)
            rot = a % 360
            if 90 < rot < 270: rot += 180
            t = (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{clr}" text-anchor="middle" '
                 f'dominant-baseline="central" transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{esc(txt)}</text>')
        else:
            t = (f'<text x="{x:.1f}" y="{y + size * 0.36:.1f}" font-size="{size}" fill="{clr}" '
                 f'text-anchor="middle">{esc(txt)}</text>')
        for col, op in ground(r_):                   # podklad v barvě prstence pod popiskem
            h = styly.halo(t, col)
            labs.append(h if op >= 1.0 else f'<g aria-hidden="true" opacity="{op:g}">{h}</g>')
        labs.append(t)

    def inner_default(i, ro):                        # vnitřní poloměr: zadaný, jinak další prstenec uvnitř
        it = items[i]
        if it.get("vnitrni") is not None: return rpx(it["vnitrni"])
        nxt = [rpx(j["vnejsi"]) for j in items[i + 1:] if j.get("vnejsi") and rpx(j["vnejsi"]) < ro - 1]
        return max(max(nxt) if nxt else 0.0, ro - 0.16 * R) if it.get("druh") == "lunace" else (max(nxt) if nxt else 0.0)

    # A dial can have more than one degree ring. Only the band sharing
    # the zodiac's outer edge has room for the second row of initials.
    sunset_index = None
    if zod.get("vnejsi"):
        zodiac_outer = rpx(zod["vnejsi"])
        zodiac_width = zodiac_outer - inner_default(items.index(zod), zodiac_outer)
        if zodiac_width > 0:
            for i, item in enumerate(items):
                if item.get("druh") != "stupne" or not item.get("stupnice_zapadu"):
                    continue
                outer = rpx(item.get("vnejsi", 0))
                if outer > zodiac_outer and inner_default(i, outer) == zodiac_outer:
                    sunset_index = i
                    break
    sunset = sunset_index is not None
    if sunset:
        # Show the spring equinox. The setting arrow at 18 points to the
        # Gemini/Cancer boundary, while the Sun points to the start of Aries.
        centre = zang(SIGNS.index("rak"))
        for item in items:
            carrier = item.get("nosic") or item.get("prvek")
            if carrier and item.get("druh") == "ukazatel" and item.get("znak") == "slunce":
                ang[carrier] = zang(SIGNS.index("beran"))
        inset = min(17.5, 0.43 * zodiac_width)

    def sunset_scale(ro, ri):
        # Approximate boundaries from Smyth's plate I (1849), centred on the Gemini/Cancer boundary.
        # Paired signs have equal solar declination. Read the inner row upside down.
        edges = [centre + a for a in (-30, -22.9, -11.5, 0, 11.5, 22.9, 30)]
        divider = ri - inset * 0.22
        inner = ri - inset
        s.append('<g data-scale="sunset">')
        s.append('<title>' + T("Stupnice západů pro nastavení italských hodin",
                               "Sunset scale for setting Italian hours") + '</title>')
        for r in (divider, inner):
            x, y = pol(cx, cy, r, edges[0])
            u, v = pol(cx, cy, r, edges[-1])
            s.append(f'<path d="M{x:.1f},{y:.1f} A{r:.1f},{r:.1f} 0 0 1 {u:.1f},{v:.1f}" '
                     f'fill="none" stroke="{GOLD2}" stroke-width="0.8"/>')
        for a in edges[1:-1]:
            # The zodiac already draws the centre line up to the divider.
            tick(a, ri if a == centre else inner, ro, 1.1 if a == centre else 0.7)
        for left, right in zip(edges, edges[1:]):
            for third in (1, 2):
                tick(left + (right - left) * third / 3, divider, ri, 0.5)
        for letters, r, rotation, size in (("CAPATG", (ro + ri) / 2, 0, min(13, (ro - ri) * 0.7)),
                                           ("SSLVLC", (divider + inner) / 2, 180, min(11, inset * 0.63))):
            for letter, left, right in zip(letters, edges, edges[1:]):
                a = (left + right) / 2
                x, y = pol(cx, cy, r, a)
                s.append(f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({a + rotation:.1f} {x:.1f} {y:.1f})" '
                         f'font-size="{size:.1f}" font-weight="600" fill="{INK}" text-anchor="middle" '
                         f'dominant-baseline="central">{letter}</text>')
        s.append('</g>')

    fixed_in = [rpx(it["vnitrni"]) for it in items
                if it.get("pohyb", "pevny") != "hnany" and it.get("vnitrni") is not None]
    degrees = next((it for it in items if it.get("druh") == "stupne"), {})
    if sunset:
        tip_default = zodiac_outer
    elif degrees.get("vnitrni") is not None:
        tip_default = rpx(degrees["vnitrni"])
    else:
        tip_default = min(fixed_in) if fixed_in else R * 0.8

    def pointer(a, r0, r1, clr, znak):
        x0, y0 = pol(cx, cy, r0, a); x1, y1 = pol(cx, cy, r1, a)
        bl = pol(cx, cy, r0, a - 4); br = pol(cx, cy, r0, a + 4)
        s.append(f'<path d="M{bl[0]:.1f},{bl[1]:.1f} L{x1:.1f},{y1:.1f} L{br[0]:.1f},{br[1]:.1f} z" '
                 f'fill="{clr}" fill-opacity="0.85" stroke="{GOLD2}" stroke-width="0.6"/>')
        gx_, gy_ = pol(cx, cy, r0 + (r1 - r0) * 0.6, a)
        if znak == "slunce":
            s.append(f'<circle cx="{gx_:.1f}" cy="{gy_:.1f}" r="6.5" fill="{SUN}" stroke="{GOLD2}"/>')
            for kk in range(8):
                p1 = pol(gx_, gy_, 8, kk * 45); p2 = pol(gx_, gy_, 11.5, kk * 45)
                s.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{SUN}" stroke-width="1.2"/>')
        elif znak == "mesic":
            s.append(f'<circle cx="{gx_:.1f}" cy="{gy_:.1f}" r="7" fill="{MOON}" stroke="{GOLD2}"/>')
            s.append(f'<circle cx="{gx_ + 3.2:.1f}" cy="{gy_:.1f}" r="5.6" fill="{PAPER}"/>')

    disc_r = {}                                      # poloměr kotouče každého nosiče (pro patu ukazatele)
    for it in items:
        if it.get("nosic") and it.get("vnejsi") and it.get("druh") not in ("ukazatel", "rucka"):
            disc_r[it["nosic"]] = max(disc_r.get(it["nosic"], 0.0), rpx(it["vnejsi"]))
    all_discs = sorted(disc_r.values(), reverse=True)

    # Record the rendered positions, including repeated hour series and
    # carrier rotations. The equinox caption describes the top of the dial.
    upper_xii = []
    upper_arrows = []
    legend = []
    deferred = []                                    # středové kotouče ruček se kreslí až přes ručku
    hand_carriers = {it.get("nosic") or it.get("prvek") for it in items if it.get("druh") == "rucka"}

    def movement(it):
        m = it.get("pohyb", "pevny")
        if m == "otocny": return T("otočný, staví se rukou", "rotatable, set by hand")
        if m == "hnany":
            n = it.get("nosic")
            if n and n != it.get("prvek"):
                return T("otáčí se s: ", "turns with: ") + name(n)
            return T("poháněný strojem", "driven by the movement")
        return T("pevný", "fixed")

    def dims(it):
        if it.get("delka") is not None:
            return T("délka ", "length ") + fnum(it["delka"]) + " mm"
        if it.get("vnejsi") is not None and it.get("vnitrni") is not None:
            return f'⌀ {fnum(it["vnejsi"])} / {fnum(it["vnitrni"])} mm'
        if it.get("vnejsi") is not None:
            return f'⌀ {fnum(it["vnejsi"])} mm'
        return ""

    def draw(i, it):
        d = it.get("druh")
        ro = rpx(it["vnejsi"]) if it.get("vnejsi") is not None else 0.0
        ri = inner_default(i, ro) if ro else 0.0
        mid = (ro + ri) / 2
        wid = ro - ri
        out = outline(it) if ro else (0.0, 0.0, 0.0)
        inn = inner_outline(i, ri) if ro else (0.0, 0.0, 0.0)
        pid = it.get("prvek") or it.get("nosic") or cif["id"]
        if links is not None and ro and d not in ("rucka", "ukazatel"):
            x, y = pol(cx, cy, out[1], out[2])
            ix, iy = pol(cx, cy, inn[1], inn[2])
            links.append(dict(id=pid, x=x, y=y, rx=ro, inner=ri, ix=ix, iy=iy))
        def across(f, a):                                # fraction f of the band width in direction a
            r0, r1 = reach(inn, a), reach(out, a)
            return r0 + (r1 - r0) * f
        turn = (DEMO_TURN if it.get("pohyb") == "otocny" else 0.0) + ang.get(it.get("nosic"), 0.0)
        if d == "hodiny":
            n = int(it.get("pocet", 12)); rep_ = int(it.get("opakovani", 1)); tot = n * rep_
            ring(ro, ri, GOLD if it.get("pohyb") == "otocny" else "none", 0.22)
            top = int(it["nahore"]) if str(it.get("nahore", "")).isdigit() else n
            step = 360.0 / tot
            marks = {int(m["u"]): m.get("druh") for m in it.get("znacky", []) if "u" in m}
            setting = sunset and it.get("pohyb") == "otocny" and n == 24 and marks.get(18) == "ukazatel"
            if setting:
                turn = centre - (18 - top) * step
            hdir = -1 if it.get("smer") == "proti-smeru" else 1    # kterým směrem čísla rostou
            for j in range(tot):
                a = turn + hdir * j * step
                num = (top - 1 + j) % n + 1
                tick(a + step / 2, ri, ro, 0.5)
                txt = roman(num) if it.get("cislice") == "rimske" else str(num)
                label(a, mid - (1.5 if it.get("hmatniky") else 0), txt, round(min(12.0, wid * 0.55), 1))
                if sunset and wid > 0 and math.isclose(math.remainder(a, 360), 0, abs_tol=1e-8):
                    if txt == "XII" and it.get("pohyb", "pevny") == "pevny":
                        upper_xii.append(ri)
                    if setting and num == 18:
                        upper_arrows.append(ro)
                if it.get("hmatniky") and marks.get(num) != "dvojity-knoflik":
                    x, y = pol(cx, cy, ro - 3.2, a)
                    over.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="{GOLD2}"/>')
                mk = marks.get(num)
                if mk == "dvojity-knoflik":
                    for da in (-1.5, 1.5):
                        x, y = pol(cx, cy, ro - 3.2, a + da)
                        over.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.9" fill="{INK}"/>')
                elif mk == "ukazatel":
                    tip, base = (ri - 6, ri) if setting and num == 18 else (ro + 5, ro - 2)
                    p1 = pol(cx, cy, tip, a); p2 = pol(cx, cy, base, a - 2.2); p3 = pol(cx, cy, base, a + 2.2)
                    over.append(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} z" fill="{DUSK}" stroke="{GOLD2}" stroke-width="0.5"/>')
            rng = (f"{roman(1)}–{roman(n)}" if it.get("cislice") == "rimske" else f"1–{n}")
            main = T("číslice ", "numerals ") + rng
            if rep_ == 2: main += T(" (dvakrát)", " (twice)")
            elif rep_ > 2: main += f" ({rep_}×)"
            if hdir < 0: main += T(", proti směru hodinových ruček", ", anticlockwise")
            if it.get("prvek"): main += " — " + name(it["prvek"])
        elif d == "minuty":
            n, every = int(it.get("pocet", 60)), int(it.get("cislovani", 5))
            ring(ro, ri)
            for j in range(n):
                big = every and j % every == 0
                tick(turn + j * 360.0 / n, ro, ro - wid * (0.36 if big else 0.2), 1.2 if big else 0.6)
            for j in range(every, n + 1, every) if every else ():
                label(turn + j * 360.0 / n, ri + wid * 0.3, str(j), round(min(11.0, wid * 0.42), 1))
            main = T(f"minutové dělení, {n} dílků", f"minute track, {n} divisions")
        elif d == "stupne":
            dd = float(it.get("deleni", 5))
            ring(ro, ri)
            nn = int(round(30 / dd))
            for si in range(12):
                if i == sunset_index and SIGNS[si] in ("blizenci", "rak"):
                    if SIGNS[si] == "rak":
                        tick(zang(si, 30), ri, ro, 0.9)
                    continue
                for q in range(nn):
                    a = zang(si, (q + 1) * dd)
                    tick(a, ri, ro if q == nn - 1 else ri + wid * 0.45, 0.9 if q == nn - 1 else 0.5)
                    if styly.keep("fine"):       # drobné číslice stupňů (prezentace je vynechá)
                        label(zang(si, (q + 0.5) * dd), ri + wid * 0.68, f"{(q + 1) * dd:g}", round(min(6.5, wid * 0.32), 1), THIN)
            main = T(f"dělení zvěrokruhu po {dd:g}°", f"zodiac divided every {dd:g}°")
            if i == sunset_index:
                sunset_scale(ro, ri)
                main = T(f"dělení po {dd:g}° a stupnice západů", f"{dd:g}° divisions and sunset scale")
        elif d == "zverokruh":
            ring(ro, ri, circles=(out, inn))
            for si in range(12):
                a = zang(si, 0)
                tick(a, reach(inn, a), reach(out, a), 0.9)
                a = zang(si, 15)
                shift = across(0.5, a) - mid             # the band moves with its eccentric circles
                compact = sunset and it is zod and SIGNS[si] in ("blizenci", "rak")
                web = styly.is_web()             # větší písmo: značka a jméno od sebe dál, značka menší
                symbol_r = ri + (wid - inset) * 0.7 if compact else mid + wid * (0.13 if web else 0.2)
                symbol_size = (wid - inset) * 0.48 if compact else wid * (0.42 if web else 0.3)
                label(a, symbol_r + shift, ZOD[si] + "\ufe0e", round(min(17.0, symbol_size), 1), GOLD2,
                      font="'Apple Symbols','Segoe UI Symbol','Noto Sans Symbols2','DejaVu Sans',sans-serif")
                name_r = ri + (wid - inset) * 0.25 if compact else mid - wid * (0.34 if web else 0.3)
                label(a, name_r + shift, T(SIGN_CS[si], SIGN_EN[si]), round(min(8.0, wid * 0.2), 1), INK, along=compact)
            main = T("zvěrokruh — 12 znamení", "zodiac — 12 signs")
        elif d == "napis":
            ring(ro, ri, circles=(out, inn))
            tx = it.get("texty", {})
            seen = []
            edges = it.get("hranice", [])
            for q, (left, text) in enumerate(zip(edges, tx.values())):
                right = edges[(q + 1) % len(edges)]
                span = (right - left) % 360 or 360
                a = zang(0) + left * zdir
                tick(a, reach(inn, a), reach(out, a), 0.7)
                a = zang(0) + (left + span / 2) * zdir
                r_ = across(0.5, a)
                room = 0.85 * math.radians(span) * r_ / sum(0.36 if ch == "I" else 0.72 for ch in text)
                label(a, r_, text, round(min(10.0, wid * 0.42, room), 1), INK, along=True)
            for si, sg in enumerate(SIGNS):
                if sg in tx and not edges:
                    a = zang(si, 0)
                    tick(a, reach(inn, a), reach(out, a), 0.6)
                    a = zang(si, 15)
                    label(a, across(0.5, a), tx[sg], round(min(7.0, wid * 0.5), 1), INK, along=True)
                    if tx[sg] not in seen: seen.append(tx[sg])
            for kx, v in tx.items():
                if kx not in SIGNS and v not in seen: seen.append(v)
            if len(seen) > 4:                        # dlouhý výčet by přetekl přes okraj legendy
                seen = [" · ".join(seen[:2]) + " … " + seen[-1] + f" ({len(seen)})"]
            main = T("nápisy: ", "inscriptions: ") + " · ".join(seen)
        elif d == "lunace":
            a0 = ang.get(it.get("nosic"), 0.0)
            sgn = -1 if it.get("smer") == "proti-smeru" else 1     # kterým směrem čísla rostou
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{ro:.1f}" fill="#efe2bd"/>')
            ring(ro, ri)
            for dday in range(1, 30):
                a = a0 + sgn * dday / LUNATION * 360
                tick(a, ro, ro - wid * 0.3, 0.6)
                label(a, ri + wid * 0.36, str(dday), round(min(7.0, wid * 0.42), 1), INK)
            tick(a0, ro, ri, 1.0)
            main = T("stupnice stáří Měsíce 1–29½", "scale of the age of the Moon 1–29½")
            rd = P.get(it.get("prvek"), {}).get("cte") or {}
            if rd.get("ukazatel") in ang and rd.get("stupnice") in ang:
                age = ((ang[rd["ukazatel"]] - ang[rd["stupnice"]]) * sgn % 360) / 360 * LUNATION
                main += T(f" (zde {fnum(round(age, 1))} d)", f" (here {fnum(round(age, 1))} d)")
        elif d == "aspekty":
            a0 = ang.get(it.get("nosic"), 0.0)
            inner = [r_ for r_ in all_discs if r_ < 1e9]
            ra = ro if ro else (min([rpx(j["vnejsi"]) - (rpx(j["vnejsi"]) - inner_default(items.index(j), rpx(j["vnejsi"])))
                                     for j in items if j.get("druh") == "lunace" and j.get("vnejsi")] + [R * 0.4]))
            def poly(nv, off=0.0, w=0.9):
                pts = [pol(cx, cy, ra, a0 + off + q * 360.0 / nv) for q in range(nv)]
                dpath = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " z"
                s.append(f'<path d="{dpath}" fill="none" stroke="{GOLD2}" stroke-width="{w}"/>')
            poly(3); poly(4); poly(3, 60.0, 0.6)       # trojúhelník, čtverec, druhý trojúhelník = šesticípá hvězda
            main = T("obrazec aspektů", "aspect figure")
        elif d == "kotouc":
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{ro:.1f}" fill="#e6d6a8" stroke="{GOLD2}" stroke-width="1"/>')
            s.append(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{GOLD2}"/>')
            main = T("kotouč: ", "disc: ") + name(it["prvek"]) if it.get("prvek") else T("kotouč", "disc")
        elif d in ("ukazatel", "rucka"):
            flush()
            car = it.get("nosic") or it.get("prvek")
            a = ang.get(car, 0.0)
            tip = rpx(2 * it["delka"]) if it.get("delka") is not None else tip_default
            if d == "rucka":
                hand_region(links, pid, cx, cy, a, -16, tip+7)
                x1, y1 = pol(cx, cy, tip, a); bx, by = pol(cx, cy, 16, a + 180)
                s.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
                p1 = pol(cx, cy, tip + 7, a); p2 = pol(cx, cy, tip - 9, a - 2.4); p3 = pol(cx, cy, tip - 9, a + 2.4)
                s.append(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} z" fill="{INK}"/>')
                main = T("ručka: ", "hand: ") + name(it.get("prvek"))
            else:
                own = disc_r.get(car)
                base = own if own else max([r_ for r_ in all_discs if r_ < tip] + [8.0])
                hand_region(links, pid, cx, cy, a, base*0.92, tip)
                pointer(a, base * 0.92, tip, SUN if it.get("znak") == "slunce" else MOON, it.get("znak"))
                main = T("ukazatel: ", "pointer: ") + name(it.get("prvek"))
        else:
            main = str(d)
        return main

    for i, it in enumerate(items):
        if it.get("druh") == "kotouc" and it.get("nosic") in hand_carriers:
            deferred.append((i, it)); legend.append((i, it, None)); continue
        legend.append((i, it, draw(i, it)))
    flush()
    done = {i: draw(i, it) for i, it in deferred}
    flush()
    legend = [(i, it, done.get(i, m)) for i, it, m in legend]

    # --- popis prstenců: od okraje ke středu ---
    s.append(f'<text x="{lx}" y="104" font-size="12.5" fill="{INK}" font-style="italic">'
             f'{T("Od okraje ke středu", "From the rim to the centre")}</text>')
    rowh = min(38.0, 420.0 / max(1, len(legend)))
    for q, (i, it, main) in enumerate(legend):
        y = 128 + q * rowh
        if links is not None:
            links.append(dict(id=it.get("prvek") or it.get("nosic") or cif["id"],
                              x=lx+165, y=y+1, rx=165, ry=min(13, rowh/2), label=True))
        s.append(f'<circle cx="{lx + 8}" cy="{y - 4:.1f}" r="8.5" fill="none" stroke="{GOLD2}" stroke-width="0.9"/>')
        s.append(f'<text x="{lx + 8}" y="{y:.1f}" font-size="10" fill="{GOLD2}" text-anchor="middle">{q + 1}</text>')
        s.append(f'<text x="{lx + 24}" y="{y - 1:.1f}" font-size="11.5" fill="{INK}">{esc(main)}</text>')
        off = T(f'střed {fnum(it["vystrednost"])} mm mimo osu', f'centre {fnum(it["vystrednost"])} mm off the axis') \
            if it.get("vystrednost") else ""
        sub = " · ".join(x for x in (movement(it), dims(it), off) if x)
        if i == sunset_index and any(arrow <= xii for arrow in upper_arrows for xii in upper_xii):
            sub += T(" · šipka u 18 pod XII při rovnodennosti", " · arrow at 18 under XII at the equinox")
        s.append(f'<text x="{lx + 24}" y="{y + 12:.1f}" font-size="9.5" fill="{THIN}">{esc(sub)}</text>')

    shifted = [(it, outline(it)) for it in items if it.get("vystrednost")]
    if shifted:
        s += eccentric_notes(shifted, cx, cy, lx, 128 + len(legend) * rowh, reach, name, fnum)
    return s


ECCENTRIC = ("#a8322a", "#3f7a3c", "#2b6291")            # one colour for each shifted circle


def eccentric_notes(shifted, cx, cy, lx, top, reach, name, fnum):
    """Marks eccentric circles on the dial and explains them in an enlarged diagram.

    On the dial, to scale: a dashed circle about the axis shows where a concentric ring would
    lie. In the diagram the shifts are enlarged by a stated factor. Circles that would then
    cross a wider one are left out of it. With a line of apsides two equal arcs of the shifted
    circle show why the Sun seems slower near the apogee.
    """
    s = ['<g data-note="eccentricity">']
    def line(x1, y1, x2, y2, clr, w=1.0, dash=""):
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{clr}" stroke-width="{w}"'
                 + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')
    def circle(x, y, r, clr, w=1.0, dash="", fill="none"):
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{clr}" stroke-width="{w}"'
                 + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')
    def text(x, y, txt, clr=INK, size=10, anchor="start", extra=""):
        s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{clr}" text-anchor="{anchor}"{extra}>{esc(txt)}</text>')

    colours = {id(it): ECCENTRIC[q % len(ECCENTRIC)] for q, (it, _) in enumerate(shifted)}
    solar = next(((it, c) for it, c in shifted if it.get("apsidy")), None)
    main, (r, e, a0) = solar or max(shifted, key=lambda x: x[1][0])
    clr = colours[id(main)]
    # --- on the dial, to scale ---
    circle(cx, cy, r, clr, 1.1, "5 3")
    if solar:
        for a, word in ((a0, T("apogeum", "apogee")), (a0 + 180, T("perigeum", "perigee"))):
            edge = reach((r, e, a0), a)
            line(*pol(cx, cy, edge - 9, a), *pol(cx, cy, edge + 13, a), clr, 1.6)
            x, y = pol(cx, cy, r + e + 14, a)
            rot = a % 360
            if 90 < rot < 270: rot += 180
            t = (f'<text x="{x:.1f}" y="{y:.1f}" font-size="10" fill="{clr}" text-anchor="middle" font-weight="600" '
                 f'dominant-baseline="central" transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{word}</text>')
            s.extend((styly.halo(t, PAPER), t))

    # --- enlarged diagram ---
    size = 80.0
    k = size / r
    factor = next((f for f in (5, 4, 3, 2) if e * f < 0.25 * r), 1)
    drawn = []
    for it, (r_, e_, a_) in sorted(shifted, key=lambda x: (x[0] is not main, -x[1][0])):
        c = (r_ * k, e_ * k * factor, a_)
        if all(abs(reach(c, a) - reach(d, a)) > 2 for _, d in drawn for a in range(0, 360, 5)):
            drawn.append((it, c))
    x0, y0 = lx + 98, top + 116
    text(lx, top + 6, T(f"Výstřednost kruhů (posun zvětšen {factor}×)", f"Eccentric circles (shift enlarged {factor}×)")
         if factor > 1 else T("Výstřednost kruhů", "Eccentric circles"), size=12.5, extra=' font-style="italic"')
    if solar:                                        # equal arcs about the centre of the circle
        c = pol(x0, y0, drawn[0][1][1], a0)
        for a in (a0, a0 + 180):
            (x1, y1), (x2, y2) = pol(*c, size, a - 20), pol(*c, size, a + 20)
            s.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} A{size:.1f},{size:.1f} 0 0 1 {x2:.1f},{y2:.1f} z" '
                     f'fill="{clr}" fill-opacity="0.16" stroke="{clr}" stroke-width="0.7"/>')
            s.append(f'<path d="M{x1:.1f},{y1:.1f} A{size:.1f},{size:.1f} 0 0 1 {x2:.1f},{y2:.1f}" '
                     f'fill="none" stroke="{clr}" stroke-width="4"/>')
    circle(x0, y0, size, clr, 1.0, "4 3")
    if solar:
        p, q = pol(x0, y0, size + e * k * factor + 5, a0), pol(x0, y0, size + 5, a0 + 180)
        line(*p, *q, clr, 0.8, "8 2 1.5 2")
        for a, d, word in ((a0, size + e * k * factor + 12, "A"), (a0 + 180, size + 12, "P")):
            x, y = pol(x0, y0, d, a)
            text(x, y + 3.6, word, clr, 11, "middle", ' font-weight="600"')
    for it, (r_, e_, a_) in drawn:
        x, y = pol(x0, y0, e_, a_)
        circle(x, y, r_, colours[id(it)], 1.6)
        circle(x, y, 2.4, colours[id(it)], 0.5, fill=colours[id(it)])
    line(x0 - 6, y0, x0 + 6, y0, INK, 1.4); line(x0, y0 - 6, x0, y0 + 6, INK, 1.4)

    tx, y = lx + 212, top + 42
    line(tx, y - 3.5, tx + 12, y - 3.5, INK, 1.4); line(tx + 6, y - 9.5, tx + 6, y + 2.5, INK, 1.4)
    text(tx + 20, y, T("osa otáčení", "axis of rotation"), size=9.5)
    line(tx, y + 14.5, tx + 13, y + 14.5, clr, 1.2, "4 3")
    text(tx + 20, y + 18, T("kruh soustředný s osou", "circle about the axis"), size=9.5)
    for q, (it, _) in enumerate(drawn):
        y2 = y + 40 + q * 27
        circle(tx + 6, y2 - 3.5, 3.4, colours[id(it)], 0.5, fill=colours[id(it)])
        text(tx + 20, y2, name(it.get("prvek")), size=9.5)
        text(tx + 20, y2 + 11.5, T(f'střed {fnum(it["vystrednost"])} mm k {fnum(it.get("vystrednost_uhel", 0))}°',
                                 f'centre {fnum(it["vystrednost"])} mm towards {fnum(it.get("vystrednost_uhel", 0))}°'),
             THIN, 9.5)
    if solar:
        for q, row in enumerate(T(("Podle Ptolemaia je Země v ose a Slunce (A apogeum, P perigeum)",
                                   "obíhá rovnoměrně po posunutém kruhu. Oba silné oblouky urazí za",
                                   "stejnou dobu, ale z osy je úhel u apogea menší a Slunce pomalejší."),
                                  ("In Ptolemy's theory the Earth is on the axis and the Sun (A apogee,",
                                   "P perigee) moves evenly on the shifted circle. Both thick arcs take the",
                                   "same time, but from the axis the Sun looks slower near the apogee."))):
            text(lx, top + 226 + q * 13, row, THIN, 9.5)
    s.append('</g>')
    return s


def render(doc, links=None):
    names = indicators(doc)
    has = " ".join(n.lower() for n, _ in names)
    astro = all(celestial_hands(names))
    ital = ("ital" in has) or ("koncentr" in has)
    cal = "kalend" in has or "calendar" in has
    sab, cif = dial_def(doc)                  # výslovná volba šablony modelem má přednost před odhadem
    if sab:
        astro, ital, cal = sab == "astrolab", sab == "koncentricky", sab == "kalendar"
    shifted = sab == "prstence" and any(it.get("vystrednost") for it in cif.get("prstence", []))
    W, H = 940, 764 if shifted else 560          # room for the diagram of eccentric circles
    styly.canvas(W)                              # nejmenší písmo stylu se odvíjí od šířky plátna
    s = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
         f'font-family="{styly.FONT}" role="img">',
         f'<defs></defs>', f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
    hl = doc.get("hlavicka", {})
    s.append(f'<text x="40" y="38" font-size="21" fill="{INK}">{esc(hl.get("nazev",""))}</text>')
    if sab == "prstence":
        sub = T("Pohled na číselník (vrstva D). Prstence podle modelu, v měřítku; polohy kotoučů "
                "a natočení otočných prstenců jsou ukázkové.",
                "Dial view (layer D). Rings as described by the model, to scale; the positions of the "
                "discs and the setting of the rotatable rings are illustrative.")
    elif astro:
        sub = ("Pohled na číselník (vrstva D). Astroláb = stereografická projekce ZE SEV. pólu "
               "(Rak vnější, Kozoroh vnitřní); polohy ukazatelů ilustrativní.")
    elif ital:
        sub = "Pohled na číselník (vrstva D). Soustředné stupnice (italské + francouzské hodiny, minuty); polohy ilustrativní."
    else:
        sub = "Pohled na číselník (vrstva D) — schematicky. Polohy ukazatelů jsou ilustrativní."
    missing_rings = sab == "prstence" and not cif.get("prstence")
    if styly.keep("subtitle") and not missing_rings:
        s.append(f'<text x="40" y="58" font-size="12" fill="{THIN}">{sub}</text>')
    # defs (clipy) musí být uvnitř svg; vložíme je z astrolabe() na začátek
    body = []
    parts = doc["stroj"].get("prvky", [])
    if astro:
        body += astrolabe(280, 300, 218, names, links, parts)
    elif ital:
        body += concentric(300 if cal else 470, 300, 218, names, links, parts)
        if links is not None:
            for p in parts:
                if p.get("typ") == "cifernik":
                    links.append(dict(id=p["id"], x=300 if cal else 470, y=300, rx=218))
    if cal:
        if links is not None:
            for p in parts:
                if p.get("druh") == "kalendar" or p.get("sablona") == "kalendar":
                    links.append(dict(id=p["id"], x=710, y=318, rx=150))
        body += calendar(710, 318, 150, names)
    if sab == "prstence" and not missing_rings:
        body += rings(doc, cif, 292, 372 if shifted else 316, 262 if shifted else 226, 572, links)
    if not body:
        message = "Pro tento stroj zatím není šablona číselníku."
        if missing_rings:
            message = T("Do pole „prstence“ doplňte alespoň jeden prstenec.",
                        "Add at least one ring to the “prstence” list.")
        body.append(f'<text data-placeholder="dial" x="{W/2}" y="{H/2}" font-size="14" '
                    f'fill="{THIN}" text-anchor="middle">{message}</text>')
    # clipPath musí být před použitím — astrolabe je vrací jako první prvky, OK
    s += body
    if styly.keep("stamp"):
        s.append(f'<text x="{W-30}" y="{H-16}" font-size="10" fill="{THIN}" text-anchor="end" font-style="italic">horonotace · vrstva D (číselník)</text>')
    s.append('</svg>')
    return "\n".join(s)


def run(src, out):
    doc = load_model_file(src, cli=__name__ == "__main__")
    svg = styly.finish(i18n.localize(render(doc), LANG))
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    open(out, "w").write(svg)
    print(f"→ {out}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a.startswith("--lang="):
            LANG = a.split("=", 1)[1]
    styly.from_argv(sys.argv[1:], "D")          # --styl=web|tisk|prezentace
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) >= 2:
        run(args[0], args[1])
    else:
        run("examples/praga-orloj.yaml", "render/praga-orloj-cifernik.svg")

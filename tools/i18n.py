#!/usr/bin/env python3
"""Lokalizace vykreslených SVG (horonotace). CZ je zdroj; EN se získá:
- u render_svg / render_dial / render_front post-zpracováním textových uzlů (`localize`),
- u symboly.py přímo z pole `en` v datech (žádná kolize slug×termín).

Slovník `TR` mapuje ZOBRAZOVANÝ český řetězec → anglický. Slugy (ASCII kebab-case)
zde NEJSOU, takže zůstávají beze změny.
"""
import html
import re

CAT = {
    "Pohon": "Drive", "Soukolí": "Gearing", "Krokové kolo": "Escape wheel",
    "Kotva / krok": "Anchor / escapement", "Oscilátor": "Oscillator",
    "Bicí": "Striking", "Ukazovací": "Indication", "Speciální": "Special",
    "Krok": "Escapement",
}

TR = {
    # --- nadpisy / podtituly ---
    "Věžní hodiny — typický stroj (jicí + bicí)": "Tower clock — typical movement (going + striking)",
    "Italský věžní stroj (imaginární)": "Italian tower movement (imaginary)",
    "buben": "drum",
    "barva = jednotlivá dráha (osa/trubka) · délka úsečky v rámu podle roztečného průměru":
        "colour = individual path (arbor/tube) · bars in the frame scaled by pitch diameter",
    "Astroláb": "Astrolabe", "Kalendárium": "Calendar",
    "Oprava Měsíce (1866)": "Lunar correction (1866)",
    "Mikuláš z Kadaně, výpočet Jan Šindel (1410). Chronometr Romuald Božek (1866) · 1410 (s pozdějšími rekonstrukcemi)":
        "Mikuláš of Kadaň, calculations by Jan Šindel (1410). Romuald Božek’s chronometer (1866) · 1410 (with later restorations)",
    "Staroměstský orloj — astronomický číselník": "Prague Old-Town astronomical dial",
    "Horonotace — list symbolů (vrstva C)": "Horonotace — sheet of symbols (layer C)",
    "19. století": "19th century",
    "ilustrativní (sloh 16.–17. stol.)": "illustrative (16th–17th c. style)",
    "Pohled na číselník (vrstva D). Astroláb = stereografická projekce ZE SEV. pólu (Rak vnější, Kozoroh vnitřní); polohy ukazatelů ilustrativní.":
        "Dial view (layer D). Astrolabe = stereographic projection FROM THE NORTH pole (Cancer outer, Capricorn inner); indicator positions are illustrative.",
    "Pohled na číselník (vrstva D). Soustředné stupnice (italské + francouzské hodiny, minuty); polohy ilustrativní.":
        "Dial view (layer D). Concentric scales (Italian + French hours, minutes); positions illustrative.",
    "Schematické značky komponent. Slug = hodnota pole typ; termín dle glosáře horologicka-terminologie.":
        "Schematic component symbols. Slug = value of the typ field; term per the horologicka-terminologie glossary.",
    "kola = roztečné kružnice (⌀ ∝ zubům) · záběr = dotyk kružnic · režim: schématický (z počtu zubů)":
        "wheels = pitch circles (⌀ ∝ teeth) · mesh = circles touching · mode: schematic (from tooth counts)",
    "— čelní pohled": "— front view",
    # --- rám / legenda / elevace ---
    "Rám — flatbed": "Frame — flatbed", "Rám — klecový": "Frame — birdcage",
    "barva = jednotlivá dráha (osa/trubka) · délka úsečky kola ∝ roztečnému průměru (∝ z)":
        "colour = individual path (arbor/tube) · wheel-bar length ∝ pitch diameter (∝ z)",
    "klíny = kolo spojené se svou dráhou": "squares = wheel fixed to its path",
    "osa (nejdelší) + kratší trubky → ukazatele": "axis (longest) + shorter tubes → indicators",
    "jicí soukolí": "going train", "zuby nedoloženy": "no tooth counts",
    "na straně ciferníku (mimo rám)": "on the dial side (outside the frame)",
    "Regulace bití": "Striking regulation",
    "závaží": "weight", "kyvadlo 2 s": "pendulum 2 s", "kyvadlo": "pendulum",
    "natahování": "winding", "natahování klikou": "winding by crank",
    "natahování klíčkem": "winding by key", "pérovník": "mainspring barrel", "pero": "mainspring",
    "šnek (závitek)": "fusee", "řetízek": "fusee chain", "střívko": "gut line",
    "krok: kotvový": "escapement: recoil anchor",
    "krok: vřetenový (foliotový)": "escapement: verge (foliot)",
    "krok: vřetenový": "escapement: verge", "lihýř": "foliot", "vřeteno": "verge", "kotva": "anchor",
    "zarážka nátahu": "fusee stop", "struna": "line", "zvon": "bell",
    "natahování klíčkem, 8 otáček": "winding by key, 8 turns",
    "táž hřídel — prochází deskou k ciferníku": "same arbor — passes through the plate to the dial",
    "kroužek = kolo drží třením": "ring = wheel held by friction",
    "krokový převod": "stepped transmission",
    "▲ minuty": "▲ minutes", "▲ fáze Měsíce": "▲ Moon phase",
    # --- ústrojí (názvy bloků z modelu) + kategorie sdílené ---
    "Jicí soukolí": "Going train", "Bicí soukolí (počitadlové)": "Striking train (count-wheel)",
    "Astroláb (Slunce / Měsíc / zvěrokruh)": "Astrolabe (Sun / Moon / zodiac)",
    "Fáze Měsíce (polostříbřená koule)": "Moon phase (semi-silvered sphere)",
    "Kalendárium (deska)": "Calendarium (plate)",
    # --- Čechovy hodiny (1525): názvy z modelu ---
    "Stolní hodiny Jakuba Čecha (1525)": "Table clock by Jakub Čech (1525)",
    "Hodinový signál": "Hour signal", "Ukazovací ústrojí": "Motion work",
    "Slunce a Měsíc": "Sun and Moon", "Lihýř": "Foliot",
    "hodiny (24 h)": "hours (24 h)", "Slunce ve zvěrokruhu": "Sun in the zodiac",
    "Měsíc ve zvěrokruhu": "Moon in the zodiac", "stáří Měsíce": "age of the Moon",
    "aspekty": "aspects", "staročeské (italské) hodiny": "Old Bohemian (Italian) hours",
    "Slunce": "Sun", "Měsíc": "Moon", "zvěrokruh": "zodiac", "kalendář": "calendar",
    # --- číselník (astroláb / koncentrický) ---
    "dies (den)": "dies (day)", "jarní bod": "vernal point",
    "staročeský čas": "Old Bohemian time", "staročeský čas (otočný prsten)": "Old Bohemian time (rotating ring)",
    "koncentrický číselník (imaginární italský stroj)": "concentric dial (imaginary Italian movement)",
    "kalendárium — 365 dílů, deska J. Mánes": "calendarium — 365 divisions, plate by J. Mánes",
    # --- razítka ---
    "horonotace · vrstva C": "horonotace · layer C",
    "horonotace · vrstva D (číselník)": "horonotace · layer D (dial)",
    "horonotace · vrstva E": "horonotace · layer E",
    "horonotace · list symbolů": "horonotace · symbol sheet",
    # --- regulace bití (popisky pák v elevaci) ---
    "vypouštěcí páka": "lifting piece", "závěrná páka": "locking-plate detent",
    "kladivo": "hammer", "cimbál": "bell", "početník": "rack",
    # --- měsíce (kalendárium) ---
    "led": "Jan", "úno": "Feb", "bře": "Mar", "dub": "Apr", "kvě": "May", "čvn": "Jun",
    "čvc": "Jul", "srp": "Aug", "zář": "Sep", "říj": "Oct", "lis": "Nov", "pro": "Dec",
    # --- <desc> (přístupnost) ---
    "Schématická elevace soukolí (horonotace, vrstva C).": "Schematic gear elevation (horonotace, layer C).",
    # --- názvy bloků / štítky bez diakritiky (ID prvků, kategorie jako názvy ústrojí) ---
    "Krok": "Escapement", "Oscilátor": "Oscillator", "Pohon": "Drive", "Soukolí": "Gearing",
    "Bicí": "Striking", "Ukazovací": "Indication", "Speciální": "Special",
    "Oscilátor (kyvadlo)": "Oscillator (pendulum)", "Vřetenový krok": "Verge escapement",
    "vetrnik": "fly", "pocitadlo": "count wheel", "going": "going wheel",
    "Mikuláš z Kadaně; výpočet Jan Šindel (1410). Chronometr Romuald Božek (1866) · 1410 (s…":
        "Mikuláš of Kadaň; calc. Jan Šindel (1410). Chronometer Romuald Božek (1866) · 1410 (s…",
    # --- ostatní příklady: názvy z modelů (nadpisy, ústrojí, ukazatele) ---
    "Astronomická indikace — astroláb (ukázka)": "Astronomical indication — astrolabe (example)",
    "Astrolábová indikace": "Astrolabe indication", "Fáze Měsíce": "Moon phase",
    "faze-mesice": "Moon phase",
    "Staroměstský orloj — čtyři strany dle Táborského (1570)":
        "Prague Old-Town clock — four “sides” after Táborský (1570)",
    "jádro Mikuláš z Kadaně 1410; popis Jan Táborský z Klokotské Hory 1570 · 1410 / stav popsaný…":
        "core Mikuláš of Kadaň 1410; described by Jan Táborský of Klokotská Hora 1570 · 1410 / state…",
    "1 · minutní": "1 · minute", "2 · spouštěcí": "2 · let-off",
    "3 · bicí (věž)": "3 · striking (tower)", "4 · astronomická": "4 · astronomical",
    "krok": "escapement", "zvonec": "small bell",
    "svátky (na „předním kole\")": "feast days (on the “front wheel”)",
    "Ukázkový jicí stroj": "Example going movement", "ilustrativní": "illustrative",
    "Věžní hodiny — ukázkový stroj": "Tower clock — example movement",
    "italské hodiny": "Italian hours", "minuty": "minutes",
    "deska": "plate",
    # --- druhy kroku a členy regulace bití, které příklady zatím nekreslí (termíny jako v listu symbolů) ---
    "krok: Grahamův": "escapement: Graham deadbeat", "krok: Amantův": "escapement: Amant pin-wheel",
    "krok: Robertův": "escapement: Robert", "krok: Brocotův": "escapement: Brocot",
    "krok: cylindrový": "escapement: cylinder", "krok: chronometrový": "escapement: chronometer",
    "krok: volný kotvový": "escapement: lever", "krok: Hippův": "escapement: Hipp toggle",
    "posůvka": "gathering pallet", "vypouštěcí kolo": "let-off wheel", "západka početníku": "rack hook",
    "sběrací palec": "gathering pallet", "stupnice": "snail", "srdcovka": "hoop wheel",
    "šnek (fáze)": "worm (phase)",
    # --- příklady k přírůstkům 0.3 (vymyšlené stroje) ---
    "Rozvod s denním a týdenním údajem (vymyšlená ukázka)": "Take-off with daily and weekly indication (invented example)",
    "Střední a pravý čas s planetovým soukolím (vymyšlená ukázka)":
        "Mean and true time with a planetary train (invented example)",
    "Astronomické hodiny z ukázkových strojů (vymyšlený přehled)":
        "Astronomical clock made of the example movements (invented overview)",
    "Rozvod": "Take-off", "Týden": "Week", "den v týdnu": "day of the week", "denní pohyb": "daily motion",
    "Roční převod na rameni": "Annual train on the arm", "Časová rovnice": "Equation of time",
    "střední čas": "mean time", "pravý čas": "true time",
    "Jicí stroj": "Going movement", "Bicí stroj": "Striking movement", "Střední a pravý čas": "Mean and true time",
    "Pohyblivé figury": "Moving figures",
    "1 ot./h": "1 turn/h", "1 ot./d": "1 turn/d", "1 ot./d, 7 d": "1 turn/d, 7 d", "78 úderů za 12 h": "78 strokes in 12 h",
    "1 výjev za hodinu": "1 scene per hour", "1× za hodinu": "once per hour", "po bití": "after striking",
    "Pohon jicího soukolí (závaží)": "Going-train drive (weight)", "Pohon bicího soukolí (závaží)": "Striking-train drive (weight)",
    "Ukazovací ústrojí (ručky)": "Motion work (hands)",
    # --- orloj na Torrazzu v Cremoně (1583): názvy z modelu ---
    "Orloj na Torrazzu v Cremoně (1583)": "Astronomical clock of the Torrazzo, Cremona (1583)",
    "Giovanni Battista a Francesco Divizioli · 1582–1583": "Giovanni Battista and Francesco Divizioli · 1582–1583",
    "Hodinový stroj": "Clock movement", "Země (hodinová ručka)": "Earth (hour hand)",
    "Společný náhon": "Common drive", "Slunce a datum": "Sun and date",
    "Drak (uzly měsíční dráhy)": "Dragon (lunar nodes)",
    "uzly měsíční dráhy": "lunar nodes", "fáze Měsíce": "Moon phase",
    "datum (měsíc a den)": "date (month and day)", "drakonický měsíc": "draconic month",
    "drakonický rok": "draconic year", "zatmění Slunce a Měsíce": "eclipses of the Sun and Moon",
    "27,2875 d": "27.2875 d",
    # --- Fanzagův orloj v Clusone (1583): názvy z modelu ---
    "Fanzagův orloj v Clusone (1583)": "The Fanzago astronomical clock, Clusone (1583)",
    "Náhon sféry": "Drive of the sphere", "Slunce (ukazatel hodin)": "Sun (hour pointer)",
    "Zvěrokruh a kalendář": "Zodiac and calendar", "hodiny (2 × 12 h)": "hours (2 × 12 h)",
    "Kotvový krok": "Anchor escapement", "délka noci": "length of the night",
    # --- Olomoucký orloj po opravě 1810–1811: názvy z modelu ---
    "Olomoucký orloj — stav po Briegelově opravě 1810–1811":
        "Olomouc astronomical clock — after Briegel’s repair of 1810–1811",
    "oprava Johann Martin Briegel (Brügel, Bürgel) se synem; ukazovací stroj astrolábu starší…":
        "repair by Johann Martin Briegel (Brügel, Bürgel) and his son; dial work of the astrolabe older…",
    "Věžní hodiny radnice (nad orlojem, mimo jeho stroj)": "Tower clock of the Town Hall (above, separate movement)",
    "Pohon hlavního stroje": "Drive of the main movement", "Hlavní stroj (Fig. I)": "Main movement (Fig. I)",
    "Krok hlavního stroje": "Escapement of the main movement",
    "Ukazovací stroj astrolábu (Fig. VII)": "Dial work of the astrolabe (Fig. VII)",
    "Minuty a hodiny (Fig. IX)": "Minutes and hours (Fig. IX)", "Sekundový ciferník": "Seconds dial",
    "Vládci dnů v týdnu (Fig. X)": "Rulers of the weekdays (Fig. X)", "Kalendář (Fig. VIII)": "Calendar (Fig. VIII)",
    "Fáze Měsíce (Fig. XII)": "Moon phase (Fig. XII)",
    "Had, dvě hvězdy a dva měšťané": "Snake, two stars and two burghers",
    "Bicí stroj (Fig. II)": "Striking movement (Fig. II)",
    "Stroj zvonkohry (Fig. IIII, VI)": "Carillon movement (Fig. IIII, VI)",
    "Tři králové a zvířata (Fig. III, XI)": "Three Kings and animals (Fig. III, XI)",
    "Ciferník v radním sále": "Dial in the council hall",
    "Samostatné hodiny za sekundovým ciferníkem (Fig. V, jen výkres 1832)":
        "Separate clock behind the seconds dial (Fig. V, only in the 1832 drawing)",
    "vládci dnů v týdnu": "rulers of the weekdays", "fáze Měsíce na měsíční ručce": "Moon phase on the moon hand", "zvěrokruh a hvězdy": "zodiac and stars", "sekundy": "seconds", "hodiny (12 h)": "hours (12 h)",
    "á 1 h": "every 1 h",
    # --- Olomoucký orloj, návrh 1866: název z modelu ---
    "Olomoucký orloj — návrh obnovy 1866 (Hollub a Schmidt)":
        "Olomouc astronomical clock — restoration design of 1866 (Hollub and Schmidt)",
    # --- vrstva D bez šablony číselníku ---
    "Pohled na číselník (vrstva D) — schematicky. Polohy ukazatelů jsou ilustrativní.":
        "Dial view (layer D) — schematic. Indicator positions are illustrative.",
    "Pro tento stroj zatím není šablona číselníku.": "There is no dial template for this movement yet.",
}


def localize(svg, lang):
    """Post-zpracování: přeloží obsah textových uzlů dle TR (jen pro EN)."""
    if lang != "en":
        return svg

    def tr(core):
        if core in TR:
            return TR[core]
        if core.startswith("▲ ") and core[2:] in TR:     # ukazatel na straně ciferníku
            return "▲ " + TR[core[2:]]
        if core.startswith("buben ⌀"):                    # dynamický popisek bubnu
            return core.replace("buben ⌀", "drum ⌀").replace(" ot.", " turns")
        if core.startswith("pérovník ⌀"):                 # dynamický popisek pérovníku
            return core.replace("pérovník ⌀", "barrel ⌀")
        if core.startswith("krok: "):                     # nezachycený druh kroku
            return "escapement: " + core[6:]
        return None

    def repl(m):
        s = m.group(1)
        core = html.unescape(s.strip())                   # tolerance k okrajovým mezerám a entitám
        lead = s[:len(s) - len(s.lstrip())]
        trail = s[len(s.rstrip()):]
        out = tr(core)
        if out is None:
            if "⌀" not in core:
                return m.group(0)
            out = core
        if "⌀" in out:                                    # rozměry: desetinná tečka
            out = re.sub(r"(\d),(\d)", r"\1.\2", out)
        return ">" + lead + html.escape(out, quote=False) + trail + "<"

    return re.sub(r'>([^<>]+)<', repl, svg)

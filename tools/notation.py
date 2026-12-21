"""Layer A and B vocabularies. Keep Czech as the internal representation.

Only structural fields and vocabulary slots are localized. Identifiers, cross-file
references, descriptions and extension payloads are opaque in both directions.
No YAML dependency: the linear parser also works with the standard library alone.
"""


def pairs(cs, en):
    keys, values = cs.split(), en.split()
    if len(set(keys)) != len(keys) or len(keys) != len(values):
        raise ValueError(f"Invalid vocabulary for {cs}")
    return dict(zip(keys, values))


def inverse(mapping):
    result = {v: k for k, v in mapping.items()}
    if len(result) != len(mapping):
        raise ValueError("Ambiguous notation vocabulary")
    return result


FIELDS = {
    "root": pairs("horonotace hlavicka stroj reference", "horonotace header movement references"),
    "hlavicka": pairs("nazev autor misto datace typ funkce inv sbirka wikidata pozn",
                      "name author place date type functions inventory collection wikidata note"),
    "stroj": pairs("ustroji prvky hridele vazby konstrukce", "assemblies elements arbors links construction"),
    "konstrukce": pairs("typ material pohled pozn prumer", "type material view note diameter"),
    "ustroji": pairs("id typ umisteni pohon nazev popis soubor misto jistota doklad pozn",
                     "id type location drive name description file position certainty evidence note"),
    "prvek": pairs("id typ role ustroji zuby chody zuby_segmentu odkud kam jistota doklad zuby_nejistota "
                   "ozubeni ulozeni roztecny_prumer vnejsi_prumer delka zavity material prumer otacky lano "
                   "druh ukazuje pocet poloha cte nastaveni cil sablona prstence pozn perioda kompenzace",
                   "id type role assembly teeth starts sector_teeth from to certainty evidence teeth_uncertainty "
                   "toothing mounting pitch_diameter outer_diameter length coils material diameter turns rope "
                   "kind shows count position reads setting target template rings note period compensation"),
    "prstenec": pairs("druh prvek vnejsi vnitrni delka pohyb nosic cislice pocet opakovani cislovani deleni "
                      "stupnice_zapadu nahore smer texty hranice vystrednost vystrednost_uhel apsidy "
                      "znacky znak hmatniky pozn",
                      "kind element outer inner length motion carrier numerals count repeats numbering division "
                      "sunset_scale top direction texts boundaries eccentricity eccentricity_angle apsides "
                      "marks symbol touch_pins note"),
    "hridel": pairs("id nese osa perioda unasec pohyb smysl jistota doklad poloha smer azimut vyska pozn",
                    "id carries axis period carrier motion sense certainty evidence position direction azimuth height note"),
    "vazba": pairs("typ z do druh uhel pres jistota doklad pozn", "type from to kind angle via certainty evidence note"),
    "odkaz": pairs("soubor prvek", "file element"),
    "cte": pairs("stupnice ukazatel", "scale pointer"),
    "znacka": pairs("u druh", "at kind"),
    "texty": pairs("beran byk blizenci rak lev panna vahy stir strelec kozoroh vodnar ryby",
                   "aries taurus gemini cancer leo virgo libra scorpio sagittarius capricorn aquarius pisces"),
}

CHILDREN = {
    "root": {"hlavicka": "hlavicka", "stroj": "stroj"},
    "stroj": {"ustroji": "ustroji", "prvky": "prvek", "hridele": "hridel", "vazby": "vazba",
              "konstrukce": "konstrukce"},
    "prvek": {"odkud": "odkaz", "kam": "odkaz", "cte": "cte", "prstence": "prstenec"},
    "prstenec": {"znacky": "znacka", "texty": "texty"},
}

# Czech type, English type and English symbol (an omitted symbol uses <type>).
ELEMENTS = """
kolo wheel W
pastorek pinion P
zavazi weight Wt
buben drum Dr
pero mainspring Ms
perovnik barrel Ba
snek fusee Fu
retizek-snekovy fusee-chain Fc
rohatka ratchet Rt
zapadka click Ck
klika crank Cr
natahovaci-ctyrhran winding-square Ws
klicek key Ke
cevkovy-pastorek lantern-pinion Lp
krok escapement Es
krokove-kolo escape-wheel Ew
korunove-kolo crown-wheel Cw
kolickove-kolo pin-wheel Pw
cylindrove-kolo cylinder-wheel Yw
kotva anchor An
kotva-grahamova deadbeat-anchor Da
kotva-pakova lever-anchor La
vreteno verge Vg
paleta-kolikova pin-pallet Pp
cylindr cylinder Yl
detent detent De
paleta pallet Pa
kyvadlo pendulum Pd
lihyr balance-bar Bb
foliot foliot Fo
setrvacka balance Bl
vlasek hairspring Hs
zaverka locking-plate Lk
pocitadlo count-wheel Co
pocetnik rack Rk
stupnice snail Sl
srdcovka hoop-wheel Hw
posuvka gathering-pallet Gp
vypousteci-kolo let-off-wheel Lw
vypousteci-paka lifting-piece Lt
zaverna-paka locking-lever Ll
zapadka-pocetniku rack-hook Rh
sberaci-palec gathering-pin Gi
vetrnik fly Fl
kladivko hammer Hm
cimbal chime-bell Cb
zvon bell Be
cifernik dial Di
rucka hand Ha
soukoli-rucek motion-work Mw
indikace indication In
sroub-bez-konce worm Wo
vstup input Ip
vystup output Op
rameno arm Ar
segment sector Sc
vacka cam Ca
koliky pins
hvezdice star
struna-snekova fusee-line
zarazka-natahu stopwork
paka lever
kladka pulley
lano rope
hraci-valec music-cylinder
zavitek worm-thread
venec ring-gear
udrzbovy-pohon maintaining-power
remontoir remontoir
paleta-vstupni entry-pallet
paleta-vystupni exit-pallet
"""
_ROWS = [line.split() for line in ELEMENTS.strip().splitlines()]
SYMBOLS_EN = {cs: sym[0] for cs, en, *sym in _ROWS if sym}
TRAINS = pairs("J B Z", "G S C")
ASSEMBLIES = pairs("pohon soukoli-jdouci krok oscilator soukoli-bici soukoli-zvonici ukazovaci komplikace",
                   "drive going-train escapement oscillator striking-train chiming-train indication complication")
SENSE = pairs("po-smeru proti-smeru", "clockwise counterclockwise")
RINGS = pairs("hodiny minuty stupne zverokruh napis lunace aspekty kotouc ukazatel rucka",
              "hours minutes degrees zodiac inscription lunation aspects disc pointer hand")
CERTAINTY = pairs("dolozeno odvozeno predpoklad chybi", "documented inferred assumed missing")
VALUES = {
    ("hlavicka", "typ"): pairs("vezni stolni nastenne skrinove astronomicke orloj jine",
                               "tower table wall longcase astronomical astronomical-clock other"),
    ("hlavicka", "funkce"): pairs("astronomicke hodinovy-signal hodiny bici automaty kalendarni budik",
                                  "astronomical hour-signal hours striking automata calendar alarm"),
    ("konstrukce", "typ"): pairs("desky klecovy-ram flatbed-ram jine", "plates birdcage flatbed other"),
    ("konstrukce", "pohled"): pairs("zepredu zezadu", "front back"),
    ("ustroji", "typ"): ASSEMBLIES,
    ("ustroji", "umisteni"): pairs("ram cifernik", "frame dial"),
    ("ustroji", "pohon"): pairs("vlastni odvozeny", "independent derived"),
    ("prvek", "typ"): {cs: en for cs, en, *_ in _ROWS},
    ("prvek", "role"): pairs("ekliptika hlavni hodinove hvezdny jdouci kalendar kolickove mesic mesicni "
                             "mezitimni minutove pricne slunce slunecni venec vlozene spodni sekundove stridne",
                             "ecliptic great hour sidereal going calendar pin moon lunar "
                             "third center transverse sun solar ring idler barrel fourth minute"),
    ("prvek", "druh"): pairs("automat casova-rovnice faze-mesice francouzske-hodiny kalendar kotvovy "
                             "pocitadlo staroceske-hodiny vretenovy grahamuv amantuv robertuv brocotuv "
                             "valeckovy chronometrovy volny-kotvovy hippuv snura drat retez osmihran italske-hodiny astrolab "
                             "drakonicky-mesic drakonicky-rok zatmeni delka-noci tellurium planetarium equation",
                             "automaton equation-of-time moon-phase french-hours calendar recoil-anchor "
                             "count-wheel old-bohemian-hours verge deadbeat amant robert brocot "
                             "cylinder detent lever hipp cord wire chain octagonal italian-hours astrolabe "
                             "draconic-month draconic-year eclipses night-length tellurium planetarium equation") | RINGS,
    ("prvek", "ozubeni"): pairs("celni pricne korunove rohatkove koliky hvezdice snekove kuzelove vnitrni",
                                "spur transverse crown ratchet pins star worm bevel internal"),
    ("prvek", "ulozeni"): pairs("pevne treci volne", "fixed friction loose"),
    ("prvek", "kompenzace"): pairs("rostove rtutove invarove", "gridiron mercury invar"),
    ("prvek", "nastaveni"): pairs("rucni strojem", "manual driven"),
    ("prvek", "sablona"): pairs("prstence astrolab koncentricky kalendar", "rings astrolabe concentric calendar"),
    ("prstenec", "druh"): RINGS,
    ("prstenec", "pohyb"): pairs("pevny otocny hnany", "fixed rotatable driven"),
    ("prstenec", "cislice"): pairs("rimske arabske", "roman arabic"),
    ("prstenec", "nahore"): FIELDS["texty"],
    ("prstenec", "smer"): SENSE,
    ("prstenec", "znak"): pairs("slunce mesic", "sun moon"),
    ("znacka", "druh"): pairs("ukazatel knoflik dvojity-knoflik bod", "pointer knob double-knob dot"),
    ("hridel", "pohyb"): pairs("otacivy pevny kyvavy", "rotating fixed oscillating"),
    ("hridel", "smysl"): SENSE,
    ("hridel", "smer"): pairs("kolma rovnobezna", "perpendicular parallel"),
    ("vazba", "typ"): pairs("pohon zaber tok spousteni pohani blokuje spojka",
                            "drive mesh flow trigger drives blocks coupling"),
    ("vazba", "druh"): pairs("rohatka treci pevna krokovy", "ratchet friction rigid stepping"),
    **{(obj, "jistota"): CERTAINTY for obj in ("ustroji", "prvek", "hridel", "vazba")},
}
CS_FIELDS = {obj: inverse(names) for obj, names in FIELDS.items()}
CS_VALUES = {slot: inverse(names) for slot, names in VALUES.items()}


# Only extensible vocabularies need to distinguish keywords from custom names.
OPEN_SLOTS = {
    ("hlavicka", "funkce"), ("prvek", "typ"), ("prvek", "role"), ("prvek", "druh"),
    ("prvek", "kompenzace"), ("vazba", "druh"), ("znacka", "druh"),
}


def vocabulary_word(obj, field, value, *, english):
    """Translate a vocabulary slot without turning an extension into a keyword.

    An x- protects a custom name reserved in the other language. Shift existing
    prefixes by one for the same base word, so the opposite conversion undoes it.
    Ordinary extension names (including x-foo) pass through unchanged.
    """
    slot = obj, field
    source, target = (VALUES, CS_VALUES) if english else (CS_VALUES, VALUES)
    if slot in OPEN_SLOTS:
        return _open_word(value, source[slot], target[slot])
    return source[slot].get(value, value) if isinstance(value, str) else value


def _open_word(value, words, reverse):
    """Translate a keyword or escape a conflicting free name, including inscription keys."""
    if not isinstance(value, str):
        return value
    if value in words:
        return words[value]
    start = 0
    while value.startswith("x-", start):
        start += 2
    base = value[start:]
    if base in reverse and base not in words:
        return "x-" + value
    if start and base in words and base not in reverse:
        return value[2:]
    return value


# Ring tops can be numeric labels as well as zodiac signs. All other
# non-extensible slots correspond to enum constraints in both schemas.
CLOSED_SLOTS = VALUES.keys() - OPEN_SLOTS - {("prstenec", "nahore")}


def _translate(data, obj, *, source_en=False, target_en=False, keys_only=False):
    """Check structural keys even when reading Czech without translating it."""
    convert = source_en != target_en
    if isinstance(data, list):
        if not convert:
            for item in data:
                _translate(item, obj, source_en=source_en, target_en=target_en, keys_only=keys_only)
            return data
        return [_translate(item, obj, source_en=source_en, target_en=target_en, keys_only=keys_only) for item in data]
    if not isinstance(data, dict):
        return data
    names, reverse = (CS_FIELDS[obj], FIELDS[obj]) if source_en else (FIELDS[obj], CS_FIELDS[obj])
    if obj == "texty":
        if keys_only or not convert:
            return data
        return {_open_word(key, names, reverse): text for key, text in data.items()}

    result = {}
    for key, value in data.items():
        # Callers may skip schema validation. Reject the other spelling before it
        # can turn an extension into a real field or shadow an explicit one.
        if key not in names and key in reverse:
            expected = reverse[key]
            if expected in data:
                raise ValueError(f"Duplicate fields {expected!r} and {key!r} in {obj} (cs/en)")
            if source_en:
                raise ValueError(f"Use {expected!r} instead of {key!r} in English YAML")
            raise ValueError(f"V českém YAML použijte {expected!r} místo {key!r}")
        field = names.get(key, key) if source_en else key
        # Check before translation: a Czech enum in English YAML may
        # otherwise turn into a valid internal value. Form drafts keep
        # the original spelling so invalid values can still be repaired.
        slot = obj, field
        if not keys_only and slot in CLOSED_SLOTS:
            allowed = (CS_VALUES if source_en else VALUES)[slot]
            if not isinstance(value, str) or value not in allowed:
                choices = ", ".join(allowed)
                raise ValueError(f"{key}: expected one of {choices}" if source_en
                                 else f"{key}: vyberte jednu z možností {choices}")
        child = CHILDREN.get(obj, {}).get(field)
        if child:
            value = _translate(value, child, source_en=source_en, target_en=target_en, keys_only=keys_only)
        elif convert and not keys_only and slot in VALUES:
            if isinstance(value, list):
                value = [vocabulary_word(obj, field, v, english=target_en) for v in value]
            else:
                value = vocabulary_word(obj, field, value, english=target_en)
        if convert:
            result[names.get(key, key)] = value
    return result if convert else data


def is_english(doc):
    return isinstance(doc, dict) and any(k in doc for k in ("movement", "header", "references"))


def normalize(doc):
    """Read either spelling, leaving existing Czech documents untouched."""
    return _translate(doc, "root", source_en=is_english(doc))


def english_model(doc):
    return _translate(doc, "root", target_en=True)


def form_model(document):
    """Keep source values and inscription keys under the form's stable field IDs."""
    return _translate(document, "root", source_en=is_english(document), keys_only=True)


def form_document(model, english):
    """Restore source keys without interpreting editable field values."""
    return _translate(model, "root", target_en=english, keys_only=True)


def english_path(path, obj="root"):
    """Translate a structural form path, preserving indices and extension keys."""
    result = []
    for key in path.split("/"):
        if key.isdecimal():
            result.append(key)
            continue
        result.append(FIELDS.get(obj, {}).get(key, key))
        obj = CHILDREN.get(obj, {}).get(key)
    return "/".join(result)

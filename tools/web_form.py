"""Small JSON bridge to the same source-preserving edits as the desktop form."""
import json

import yaml

import form
import notation


# Display terms for choices not covered by the element glossary.
CS_LABELS = {
    "soukoli-jdouci": "jicí soukolí", "soukoli-bici": "bicí soukolí", "soukoli-zvonici": "zvonicí soukolí",
    "oscilator": "oscilátor", "ukazovaci": "ukazovací", "ram": "rám", "cifernik": "číselník",
    "vlastni": "vlastní", "odvozeny": "odvozený", "predpoklad": "předpoklad", "chybi": "chybí",
    "krokove-kolo": "krokové kolo", "korunove-kolo": "korunové kolo", "kolickove-kolo": "kolíčkové kolo",
    "cylindrove-kolo": "cylindrové kolo", "kotva-grahamova": "Grahamova kotva", "kotva-pakova": "páková kotva",
    "vreteno": "vřeteno", "paleta-kolikova": "kolíková paleta", "kladivko": "kladívko", "cimbal": "cimbál",
    "venec": "věnec", "udrzbovy-pohon": "údržbový pohon", "paleta-vstupni": "vstupní paleta",
    "paleta-vystupni": "výstupní paleta", "jdouci": "jicí", "celni": "čelní", "pricne": "příčné",
    "korunove": "korunové", "rohatkove": "rohatkové", "koliky": "kolíky", "hvezdice": "hvězdice",
    "snekove": "šnekové", "kuzelove": "kuželové", "vnitrni": "vnitřní", "pevne": "pevné",
    "treci": "třecí", "volne": "volné", "casova-rovnice": "časová rovnice", "faze-mesice": "fáze Měsíce",
    "francouzske-hodiny": "francouzské hodiny", "kalendar": "kalendář", "pocitadlo": "počítadlo",
    "staroceske-hodiny": "staročeské hodiny", "snura": "šňůra", "drat": "drát", "retez": "řetěz",
    "italske-hodiny": "italské hodiny", "astrolab": "astroláb", "planetarium": "planetárium",
    "rostove": "roštové", "rtutove": "rtuťové", "invarove": "invarové", "rucni": "ruční",
    "koncentricky": "koncentrický", "otacivy": "otáčivý", "pevny": "pevný", "kyvavy": "kývavý",
    "po-smeru": "po směru hodinových ruček", "proti-smeru": "proti směru hodinových ruček",
    "kolma": "kolmá", "rovnobezna": "rovnoběžná", "zaber": "záběr", "spousteni": "spouštění",
    "pohani": "pohání", "pevna": "pevná", "krokovy": "krokový", "vezni": "věžní", "stolni": "stolní",
    "nastenne": "nástěnné", "skrinove": "skříňové", "astronomicke": "astronomické", "jine": "jiné",
    "hodinovy-signal": "hodinový signál", "bici": "bicí", "kalendarni": "kalendářní", "budik": "budík",
    "klecovy-ram": "klecový rám", "flatbed-ram": "horizontální rám", "zepredu": "zepředu",
    "stupne": "stupně", "zverokruh": "zvěrokruh", "napis": "nápis", "kotouc": "kotouč", "rucka": "ručka",
    "otocny": "otočný", "hnany": "hnaný", "rimske": "římské", "arabske": "arabské", "byk": "býk",
    "blizenci": "blíženci", "vahy": "váhy", "stir": "štír", "strelec": "střelec", "vodnar": "vodnář",
    "mesic": "Měsíc", "slunce": "Slunce", "knoflik": "knoflík", "dvojity-knoflik": "dvojitý knoflík",
}


def new_clock(name, lang, teeth=None):
    """Start an independent document, optionally with one working gear pair."""
    machine = dict(ustroji=[], prvky=[], hridele=[], vazby=[])
    model = dict(horonotace="0.3", hlavicka=dict(nazev=name), stroj=machine)
    if teeth is not None:
        wheel, pinion = teeth
        if not all(type(count) is int and count > 0 for count in (wheel, pinion)):
            raise ValueError("Invalid tooth count")
        train, a, b = ("chod", "kolo", "pastorek") if lang == "cs" else ("train", "wheel", "pinion")
        machine.update(
            ustroji=[dict(id=train, typ="soukoli-jdouci")],
            prvky=[dict(id=a, typ="kolo", ustroji=train, zuby=wheel),
                   dict(id=b, typ="pastorek", ustroji=train, zuby=pinion)],
            hridele=[dict(id="h-" + a, nese=[a], perioda="1 h"), dict(id="h-" + b, nese=[b])],
            vazby=[dict(typ="zaber", z=a, do=b)])
    if lang == "en":
        model = notation.english_model(model)
    return yaml.safe_dump(model, allow_unicode=True, sort_keys=False, width=1000)


def inspect_fields(lang, english):
    """Offer UI-language labels but submit the document's own spelling."""
    result = {}
    for kind, fields in form.fields(lang, english).items():
        result[kind] = []
        for field in fields:
            key = field["key"]
            words = notation.VALUES.get((kind, key), {})
            labels = {(en if english else cs): (en.replace("-", " ") if lang == "en" else CS_LABELS.get(cs, cs))
                      for cs, en in words.items()}
            labels.update(field["labels"])
            result[kind].append({**field, "labels": labels,
                                 "closed": (kind, key) in notation.CLOSED_SLOTS or field["type"] == "boolean"})
    return result


def request(raw):
    req = json.loads(raw)
    lang = req["lang"]
    try:
        if req["op"] == "new":
            result = {"text": new_clock(req["name"], lang, req.get("teeth"))}
        else:
            result = form.handle_form(req)
            result.pop("calculations", None)
            if req["op"] == "inspect":
                result["fields"] = inspect_fields(lang, result["english"])
        return json.dumps(result, ensure_ascii=False, allow_nan=False)
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, yaml.YAMLError) as exc:
        if str(exc).startswith(("Still referenced · ", "Položku stále používají odkazy · ")):
            return json.dumps({"message": str(exc)})
        # Invalid YAML, shared nodes or a rejected patch must never replace the source.
        return json.dumps({"error": True})

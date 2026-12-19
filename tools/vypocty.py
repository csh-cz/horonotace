"""In-memory train calculations shared by the two editors and the CLI.

    python3 tools/vypocty.py examples/vezni-jici-bici.yaml

Only the supplied document participates. In particular, never follow file
references in a document opened in an editor.
"""
from fractions import Fraction

if __package__:
    from . import periody
else:
    if __name__ == "__main__":
        import os
        import sys
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import periody


def train_ratios(solver, machine):
    """Follow unambiguous, directed trains backwards from each output.

    Keep missing counts in the graph: a broken train must not quietly turn
    into a shorter train. A moving carrier requires the period solver instead.
    """
    incoming, outgoing = {}, {}
    ratios = {(edge["typ"], edge["z"], edge["do"]): abs(ratio) for _, _, ratio, _, edge in solver.edges}
    for edge in machine.get("vazby", []):
        if edge.get("typ") not in ("zaber", "spojka"):
            continue
        z, d = edge.get("z"), edge.get("do")
        a, b = solver.on.get(z), solver.on.get(d)
        if edge["typ"] == "spojka" and a is not None and a == b:
            # A coupling within one arbor adds no step between arbors.
            continue
        if a:
            outgoing.setdefault(a, []).append((b, edge))
        if b:
            incoming.setdefault(b, []).append((a, edge))

    def reachable(graph):
        """Trace paths from real arbors through any number of loose wheels."""
        seen = set(solver.arbors)
        pending = list(seen)
        while pending:
            for other, _ in graph.get(pending.pop(), ()):
                if other and other not in seen:
                    seen.add(other)
                    pending.append(other)
        return seen

    # Only the branch on the other side of a break can be truncated.
    # A terminal wheel on the same bearing may belong to a different train.
    start_breaks, end_breaks = {}, {}
    if len(solver.H) > len(solver.arbors):
        from_input, to_output = reachable(outgoing), reachable(incoming)
        for part, axis in solver.on.items():
            support = solver.mounts[part]
            if axis == support:
                continue
            assembly = solver.P[part].get("ustroji")
            if axis in incoming and axis not in to_output:
                start_breaks.setdefault(support, set()).add(assembly)
            if axis in outgoing and axis not in from_input:
                end_breaks.setdefault(support, set()).add(assembly)

        # An actual drive or load establishes its own endpoint, even if the
        # model omits assembly IDs. A loose part only identifies its own axis.
        for part, axis in solver.on.items():
            kind = solver.P.get(part, {}).get("typ")
            if kind in ("vstup", "buben", "perovnik", "snek", "zavitek"):
                start_breaks.pop(axis, None)
            if kind in ("vystup", "vetrnik", "krokove-kolo", "korunove-kolo"):
                end_breaks.pop(axis, None)
        for edge in machine.get("vazby", []):
            if edge.get("typ") == "pohon":
                start_breaks.pop(solver.on.get(edge.get("do")), None)

    def interrupted(breaks, axis, part):
        groups = breaks.get(axis)
        if not groups:
            return False
        # Without evidence of separate assemblies, avoid a partial ratio.
        assembly = solver.P.get(part, {}).get("ustroji")
        return not assembly or None in groups or assembly in groups

    for end in incoming:
        if end not in solver.arbors or end in outgoing:
            continue
        node, seen, product = end, set(), Fraction(1)
        while node in incoming:
            if node in seen or len(incoming[node]) != 1 or solver.arm(node) or solver.rocks(node):
                break
            seen.add(node)
            previous, edge = incoming[node][0]
            z, d = edge.get("z"), edge.get("do")
            if node == end and interrupted(end_breaks, end, d):
                break
            if previous not in incoming and interrupted(start_breaks, previous, z):
                break
            ratio = ratios.get((edge["typ"], z, d))
            if not ratio:
                break
            product *= ratio
            node = previous
        else:
            if node in solver.arbors and not solver.arm(node) and not solver.rocks(node):
                yield node, end, product


def calculate(doc, lang="cs"):
    """Produce ordered, localised rows. Unknown data never supplies a time base."""
    cs = lang == "cs"
    machine = doc.get("stroj") or {}
    sections, warnings = [], []
    report = dict(sections=sections, warnings=warnings)

    def add(title, rows):
        if rows:
            sections.append(dict(title=title, rows=[dict(label=k, value=v) for k, v in rows]))

    # The browser runs without jsonschema. Reject ambiguous identities and
    # impossible tooth counts before the solver builds its dictionaries.
    elements = machine.get("prvky", [])
    arbors = machine.get("hridele", [])
    ids = [p.get("id") for p in elements + arbors]
    if not all(isinstance(key, str) and key for key in ids) or len(set(ids)) != len(ids):
        warnings.append("Chybí ID nebo se opakuje." if cs else "Missing or duplicate ID.")
        return report
    counts = [p[k] for p in elements for k in ("zuby", "chody") if k in p]
    if any(periody.positive_count(n) is None for n in counts):
        warnings.append("Počty zubů a chodů musí být kladná celá čísla." if cs else
                        "Tooth counts and worm starts must be positive integers.")
        return report
    carried = [e for h in arbors for e in h.get("nese", [])]
    if len(set(carried)) != len(carried):
        warnings.append("Prvek je na hřídelích uveden vícekrát." if cs else
                        "An element is listed more than once on the arbors.")
        return report
    solver = periody.Solver(doc, lang)
    warnings.extend(solver.problems)
    if not solver.valid_topology:
        return report

    def duration(speed):
        return periody.show(abs(1 / speed)) if speed else ("stojí" if cs else "fixed")

    separator = " nebo " if cs else " or "
    periods, relative = [], []
    for h in solver.arbors:
        speeds = solver.absolute(h)
        if speeds is None:
            value = ("kývá" if cs else "rocks") if solver.rocks(h) else "—"
        elif not speeds:
            value = "šikmá osa" if cs else "tilted axis"
        else:
            value = separator.join(duration(n) for n in speeds)
        given = (" · zadáno" if cs else " · given") if h in solver.seeds else ""
        local = solver.local_rates(h)
        if solver.arm(h) and local:
            relative.append((h, separator.join(duration(n) for n in local) + given))
        else:
            value += given
        periods.append((h, value))

    rates, runs = [], []
    for name, part in solver.P.items():
        h = solver.on.get(name)
        # A drive's turns and escape teeth pass in its local frame.
        turns_per_hour = [n / 24 for n in solver.local_rates(h)] if h and not solver.rocks(h) else []
        kind = part.get("typ")
        if kind in ("krokove-kolo", "korunove-kolo"):
            assembly = part.get("ustroji")
            kinds = {p["druh"] for p in solver.P.values() if assembly and p.get("typ") == "krok"
                     and p.get("ustroji") == assembly and p.get("druh")}
            supported = {"kotvovy", "grahamuv", "brocotuv", "vretenovy", "foliotovy"}
            if not kinds or not kinds <= supported:
                value = "neznámý nebo nepodporovaný krok" if cs else "unknown or unsupported escapement"
            elif any(turns_per_hour) and part.get("zuby"):
                unit = "kyvů/h" if cs else "beats/h"
                value = separator.join(f"{2 * solver.count(name) * n} {unit}" for n in turns_per_hour)
            else:
                value = "chybí zuby nebo perioda" if cs else "missing teeth or period"
            rates.append((name, value))
        if kind in ("buben", "perovnik", "snek", "zavitek") or "otacky" in part:
            turns = part.get("otacky")
            groove = turns is None and kind in ("snek", "zavitek") and "zavity" in part
            if groove:
                turns = part["zavity"]
            if not turns or turns <= 0:
                value = "chybí počet otáček" if cs else "missing turn count"
            elif not any(turns_per_hour):
                value = "chybí doba otáčky" if cs else "missing revolution time"
            else:
                value = separator.join(f"{Fraction(str(turns)) / n} h" if n else duration(n)
                                       for n in turns_per_hour)
                if groove:
                    value += " · při využití celé drážky" if cs else " · assuming the entire groove is used"
            runs.append((name, value))

    add("Krok" if cs else "Escapement", rates)
    add("Doba chodu" if cs else "Running time", runs)
    add("Celkový převod" if cs else "Train ratio",
        [(f"{a} → {b}", str(r)) for a, b, r in train_ratios(solver, machine)])
    add("Doba otáčky vůči rámu" if cs else "Revolution time in the fixed frame", periods)
    add("Doba otáčky vůči ramenu" if cs else "Revolution time on the carrier", relative)
    add("Převody záběrů" if cs else "Mesh ratios",
        [(f"{v['z']} → {v['do']}", str(abs(r))) for _, _, r, _, v in solver.edges if v["typ"] == "zaber"])

    # Warn once per report. An overview can contain assumptions without any calculations.
    groups = (elements, arbors, machine.get("vazby", []), machine.get("ustroji", []))
    if sections and (any(p.get("zuby_nejistota") for p in elements) or
                     any(item.get("jistota") == "predpoklad" for group in groups for item in group)):
        warnings.append("Výpočet používá jmenovité hodnoty včetně odhadů." if cs else
                        "Calculations use nominal values including estimates.")
    return report


def lines(report):
    output = ["⚠ " + warning for warning in report["warnings"]]
    for section in report["sections"]:
        output.append(section["title"])
        output.extend(f"  {row['label']}    {row['value']}" for row in section["rows"])
    return "\n".join(output)


if __name__ == "__main__":
    import argparse
    from yaml_merge import load_model_file

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--lang", choices=("cs", "en"), default="cs")
    args = parser.parse_args()
    try:
        result = calculate(load_model_file(args.file, cli=True), args.lang)
    except (OSError, ArithmeticError, AttributeError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(lines(result) or ("Chybějí údaje." if args.lang == "cs" else "Insufficient data."))

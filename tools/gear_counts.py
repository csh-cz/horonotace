"""Integer counts shared by the renderers, layer B and the period solver."""


def positive_count(value):
    """Match schema integers such as 96.0 without accepting booleans or rounding."""
    if type(value) is int or (type(value) is float and value.is_integer()):
        return int(value) if value > 0 else None
    return None


def check_counts(model, lang):
    """Check explicit gear counts before rendering or emitting linear notation."""
    for part in (model.get("stroj") or {}).get("prvky") or []:
        if not isinstance(part, dict):
            continue
        for key in ("zuby", "chody", "zuby_segmentu"):
            if key in part and positive_count(part[key]) is None:
                message = ("Tooth counts and worm starts must be positive integers" if lang == "en"
                           else "Počet zubů a chodů musí být kladné celé číslo")
                raise ValueError(f"{part.get('id', '?')}: {message}")


def with_integer_counts(part):
    """Leave the editor's source model and arbitrary numeric dimensions untouched."""
    changes = {}
    for key in ("zuby", "chody", "zuby_segmentu", "zuby_nejistota"):
        value = part.get(key)
        if type(value) is float and positive_count(value) is not None:
            changes[key] = int(value)
    return {**part, **changes} if changes else part

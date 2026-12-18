"""Integer counts shared by the renderers, layer B and the period solver."""


def positive_count(value):
    """Match schema integers such as 96.0 without accepting booleans or rounding."""
    if type(value) is int or (type(value) is float and value.is_integer()):
        return int(value) if value > 0 else None
    return None


def with_integer_counts(part):
    """Leave the editor's source model and arbitrary numeric dimensions untouched."""
    changes = {}
    for key in ("zuby", "chody", "zuby_segmentu", "zuby_nejistota"):
        value = part.get(key)
        if type(value) is float and positive_count(value) is not None:
            changes[key] = int(value)
    return {**part, **changes} if changes else part

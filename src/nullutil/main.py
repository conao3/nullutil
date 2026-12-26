"""Null-safe building blocks that distinguish None from other falsy values."""

_NO_DEFAULT = object()


def qq(lhs, rhs):
    """Return lhs unless it is None; otherwise return rhs."""
    return lhs if lhs is not None else rhs


def qq_lazy(lhs, factory):
    """Return lhs unless it is None; otherwise call factory with no arguments."""
    return lhs if lhs is not None else factory()


def q_(instance, member, params=None):
    """Read a member or call it with params if instance is not None."""
    if instance is None:
        return None

    value = getattr(instance, member)
    if params is None:
        return value
    if isinstance(params, dict):
        return value(**params)
    if isinstance(params, (list, tuple)):
        return value(*params)
    return value(params)


def qL7(collection, index, *, default=_NO_DEFAULT):
    """Read an item, optionally returning a default for None or a missing item.

    Without a default, a None collection returns None and missing items raise
    the original KeyError or IndexError. A present item is returned as-is,
    including None.
    """
    if collection is None:
        return None if default is _NO_DEFAULT else default
    try:
        return collection[index]
    except (KeyError, IndexError):
        if default is _NO_DEFAULT:
            raise
        return default


def q_let(params, expression):
    """Evaluate expression only when its supplied arguments are not None."""
    if isinstance(params, dict):
        if any(param is None for param in params.values()):
            return None
        return expression(**params)
    if isinstance(params, (list, tuple)):
        for param in params:
            if param is None:
                return None
        return expression(*params)
    return expression(params) if params is not None else None

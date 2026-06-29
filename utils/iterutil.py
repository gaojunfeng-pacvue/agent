import functools


def list_func(func):
    """
    This decorator converts a function that returns and iterable
    and wraps the result in a list.
    """

    @functools.wraps(func)
    def _list_func(*args, **kwargs):
        iterable = func(*args, **kwargs)
        return list(iterable)

    return _list_func


def reach(obj, *keys):
    """
        This is essentially a workaround for the current lack of
        optional chaining features in Python (PEP-505).

        Provided an object and a set of keys, traverse the object
        and return the value. If at any point, a key evaluates to
        None, then return None.

        This will first attempt to use dictionary-like acces [],
        but will also use getattr() if that fails.

        For example:
        `iteruailt.reach(obj, 'a', 'b', 'c')`
        would effectively be similar to the following in ES6:
        `obj?.a?.b?.c`
    """
    current = obj
    for key in keys:
        if current is None:
            return None

        try:
            current = current[key]
        except (KeyError, IndexError, TypeError) as err:
            if isinstance(key, str):
                current = getattr(current, key, None)
            else:
                return None
    return current


def uniquify(l):
    return list(set(l))

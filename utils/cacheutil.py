import functools


def cache_one(func):
    container = {}

    @functools.wraps(func)
    def _func():
        if '_value' not in container:
            container['_value'] = func()
        return container['_value']

    return _func

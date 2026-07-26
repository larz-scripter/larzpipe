"""Lazy, composable data pipelines - a fluent chain over any iterable.

Instead of nesting ``map(filter(...))`` inside out, or building intermediate
lists, chain the operations left-to-right and evaluate lazily. Nothing runs until
you ask for a result, so infinite and huge sources are fine.

    from larzpipe import pipe

    (pipe(range(1_000_000))
        .filter(lambda x: x % 2 == 0)
        .map(lambda x: x * x)
        .take(5)
        .to_list())                 # [0, 4, 16, 36, 64]

    pipe(words).map(str.lower).distinct().group_by(len)
"""

import functools
import itertools

_UNSET = object()


def _flatten(iterables):
    for it in iterables:
        for x in it:
            yield x


def _distinct(source, key):
    seen = set()
    for x in source:
        k = key(x) if key else x
        if k not in seen:
            seen.add(k)
            yield x


def _batch(source, size):
    batch = []
    for x in source:
        batch.append(x)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def _window(source, size):
    win = []
    for x in source:
        win.append(x)
        if len(win) == size:
            yield tuple(win)
            win = win[1:]


def _tap(source, fn):
    for x in source:
        fn(x)
        yield x


class Pipe(object):
    """A lazy pipeline wrapping an iterable. Transform methods return new Pipes;
    terminal methods consume and produce a result."""

    def __init__(self, iterable):
        self._iterable = iterable

    def __iter__(self):
        src = self._iterable
        return iter(src() if callable(src) else src)

    # -- lazy transforms ---------------------------------------------------

    def map(self, fn):
        return Pipe(lambda: map(fn, self))

    def filter(self, pred):
        return Pipe(lambda: filter(pred, self))

    def flat_map(self, fn):
        return Pipe(lambda: _flatten(map(fn, self)))

    def take(self, n):
        return Pipe(lambda: itertools.islice(self, n))

    def skip(self, n):
        return Pipe(lambda: itertools.islice(self, n, None))

    def take_while(self, pred):
        return Pipe(lambda: itertools.takewhile(pred, self))

    def drop_while(self, pred):
        return Pipe(lambda: itertools.dropwhile(pred, self))

    def distinct(self, key=None):
        return Pipe(lambda: _distinct(self, key))

    def batch(self, size):
        return Pipe(lambda: _batch(self, size))

    def window(self, size):
        return Pipe(lambda: _window(self, size))

    def enumerate(self, start=0):
        return Pipe(lambda: enumerate(self, start))

    def tap(self, fn):
        return Pipe(lambda: _tap(self, fn))

    def sort(self, key=None, reverse=False):
        return Pipe(sorted(self, key=key, reverse=reverse))

    def reverse(self):
        return Pipe(list(self)[::-1])

    def zip(self, other):
        return Pipe(lambda: zip(self, other))

    def chain(self, other):
        return Pipe(lambda: itertools.chain(self, other))

    # -- terminals ---------------------------------------------------------

    def to_list(self):
        return list(self)

    def to_set(self):
        return set(self)

    def to_dict(self, key, value=None):
        return {key(x): (value(x) if value else x) for x in self}

    def reduce(self, fn, initial=_UNSET):
        if initial is _UNSET:
            return functools.reduce(fn, self)
        return functools.reduce(fn, self, initial)

    def for_each(self, fn):
        for x in self:
            fn(x)

    def count(self):
        return sum(1 for _ in self)

    def first(self, default=None):
        return next(iter(self), default)

    def sum(self):
        return sum(self)

    def min(self, **kw):
        return min(self, **kw)

    def max(self, **kw):
        return max(self, **kw)

    def any(self, pred=bool):
        return any(pred(x) for x in self)

    def all(self, pred=bool):
        return all(pred(x) for x in self)

    def group_by(self, key):
        groups = {}
        for x in self:
            groups.setdefault(key(x), []).append(x)
        return groups


def pipe(iterable):
    """Start a pipeline over ``iterable``."""
    return Pipe(iterable)

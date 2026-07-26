"""larzpipe test suite - pure stdlib unittest, zero dependencies."""

import unittest

from larzpipe import pipe


class TestTransforms(unittest.TestCase):
    def test_map_filter_take(self):
        r = (pipe(range(100))
             .filter(lambda x: x % 2 == 0)
             .map(lambda x: x * x)
             .take(5)
             .to_list())
        self.assertEqual(r, [0, 4, 16, 36, 64])

    def test_flat_map(self):
        r = pipe([[1, 2], [3], [4, 5]]).flat_map(lambda x: x).to_list()
        self.assertEqual(r, [1, 2, 3, 4, 5])

    def test_skip(self):
        self.assertEqual(pipe(range(5)).skip(2).to_list(), [2, 3, 4])

    def test_take_drop_while(self):
        self.assertEqual(pipe([1, 2, 3, 1]).take_while(lambda x: x < 3).to_list(),
                         [1, 2])
        self.assertEqual(pipe([1, 2, 3, 1]).drop_while(lambda x: x < 3).to_list(),
                         [3, 1])

    def test_distinct(self):
        self.assertEqual(pipe([1, 1, 2, 3, 3, 3]).distinct().to_list(), [1, 2, 3])

    def test_distinct_key(self):
        r = pipe(["a", "bb", "cc", "d"]).distinct(key=len).to_list()
        self.assertEqual(r, ["a", "bb"])

    def test_batch(self):
        self.assertEqual(pipe(range(7)).batch(3).to_list(),
                         [[0, 1, 2], [3, 4, 5], [6]])

    def test_window(self):
        self.assertEqual(pipe([1, 2, 3, 4]).window(2).to_list(),
                         [(1, 2), (2, 3), (3, 4)])

    def test_enumerate(self):
        self.assertEqual(pipe(["a", "b"]).enumerate().to_list(),
                         [(0, "a"), (1, "b")])

    def test_sort(self):
        self.assertEqual(pipe([3, 1, 2]).sort().to_list(), [1, 2, 3])

    def test_tap(self):
        seen = []
        r = pipe([1, 2, 3]).tap(seen.append).map(lambda x: x * 2).to_list()
        self.assertEqual(r, [2, 4, 6])
        self.assertEqual(seen, [1, 2, 3])

    def test_chain(self):
        self.assertEqual(pipe([1, 2]).chain([3, 4]).to_list(), [1, 2, 3, 4])


class TestTerminals(unittest.TestCase):
    def test_reduce(self):
        self.assertEqual(pipe(range(5)).reduce(lambda a, b: a + b), 10)
        self.assertEqual(pipe([]).reduce(lambda a, b: a + b, 100), 100)

    def test_count_first_sum(self):
        self.assertEqual(pipe(range(10)).count(), 10)
        self.assertEqual(pipe([5, 6]).first(), 5)
        self.assertEqual(pipe([]).first("none"), "none")
        self.assertEqual(pipe([1, 2, 3]).sum(), 6)

    def test_min_max(self):
        self.assertEqual(pipe([3, 1, 2]).min(), 1)
        self.assertEqual(pipe([3, 1, 2]).max(), 3)

    def test_any_all(self):
        self.assertTrue(pipe([0, 0, 1]).any())
        self.assertFalse(pipe([0, 0, 0]).any())
        self.assertTrue(pipe([1, 2, 3]).all(lambda x: x > 0))

    def test_to_dict(self):
        d = pipe(["a", "bb"]).to_dict(key=lambda s: s, value=len)
        self.assertEqual(d, {"a": 1, "bb": 2})

    def test_group_by(self):
        g = pipe(range(6)).group_by(lambda x: x % 2)
        self.assertEqual(g, {0: [0, 2, 4], 1: [1, 3, 5]})


class TestLaziness(unittest.TestCase):
    def test_lazy_infinite(self):
        import itertools
        r = pipe(itertools.count()).map(lambda x: x * 2).take(3).to_list()
        self.assertEqual(r, [0, 2, 4])

    def test_reiterable_over_list(self):
        p = pipe([1, 2, 3]).map(lambda x: x + 1)
        self.assertEqual(p.to_list(), [2, 3, 4])
        self.assertEqual(p.to_list(), [2, 3, 4])   # list source -> re-iterable


if __name__ == "__main__":
    unittest.main()

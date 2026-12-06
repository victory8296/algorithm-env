import itertools
import unittest

from benchmark import counted
from search import METHODS, naive, kmp, rabin_karp, prefix_table


class SearchTests(unittest.TestCase):
    def check(self, text, pattern):
        for name, method in METHODS.items():
            with self.subTest(method=name, text=text, pattern=pattern):
                self.assertEqual(method(text, pattern), text.find(pattern))

    def test_boundaries_and_unicode(self):
        for t, p in [("", ""), ("AB", ""), ("", "A"), ("AB", "ABC"), ("A", "A"),
                     ("ABABAC", "ABAC"), ("aAa", "Aa"), ("AAA", "AA"),
                     ("가나가나다", "가나다"), ("가🙂가🙂", "🙂가"), ("aaa", "B")]:
            self.check(t, p)

    def test_exhaustive_binary(self):
        words = lambda n: map("".join, itertools.product("AB", repeat=n))
        patterns = [p for m in range(5) for p in words(m)]
        for n in range(8):
            for text in words(n):
                for pattern in patterns:
                    self.check(text, pattern)

    def test_prefix_table(self):
        self.assertEqual(prefix_table("ABABAC"), [0, 0, 1, 2, 3, 0])

    def test_hash_collision(self):
        collisions = [0]
        self.assertEqual(rabin_karp("CCAA", "AA", modulus=2, collisions=collisions), 2)
        self.assertEqual(collisions[0], 2)

    def test_counter(self):
        self.assertEqual(counted(naive, "AAAAAAAA", "AAAB"), (-1, 20, 0, 0))
        self.assertEqual(counted(kmp, "AAAAAAAA", "AAAB"), (-1, 18, 0, 0))
        self.assertEqual(counted(rabin_karp, "AAAAAAAA", "AAAB"), (-1, 0, 5, 0))


if __name__ == "__main__":
    unittest.main()

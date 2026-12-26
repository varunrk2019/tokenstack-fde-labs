"""BUG 3: length normalisation is upside down, so LONG chunks get a bonus instead of a penalty."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hybrid import BM25


class BuggyBM25(BM25):
    def weight(self, word, i):
        tf = self.tf[i].get(word, 0)
        if not tf:
            return 0.0
        dl = len(self.toks[i])
        return self.idf[word] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.avgdl / dl))

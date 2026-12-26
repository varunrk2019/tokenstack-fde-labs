"""BUG 1: IDF goes negative for common words, so matching a common word LOWERS a chunk's score."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hybrid import BM25


class BuggyBM25(BM25):
    def __init__(self, chunks, **kw):
        super().__init__(chunks, **kw)
        self.idf = {w: math.log((self.N - n) / n) if n < self.N else -9.0 for w, n in self.df.items()}

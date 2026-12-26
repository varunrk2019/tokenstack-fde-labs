"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from hybrid import chunks_with_meta


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


chunks = chunks_with_meta()

from b1_idf import BuggyBM25 as B1
common = [{"id": f"d{i}#0", "doc": f"d{i}", "text": t, "team": "t", "audience": "all"}
          for i, t in enumerate(["vpn error 809", "vpn client install", "vpn for contractors", "printer queue full"])]
bm = B1(common)
neg = [w for w, v in bm.idf.items() if v <= 0]
check("b1_idf", not neg, f"{len(neg)} words have idf <= 0 (should be 0), e.g. {neg[:3]}; 'vpn' is in 3 of 4 chunks")

from b2_rrf import buggy_rrf
dense = [("a", 0.41), ("b", 0.40), ("c", 0.39)]
sparse = [("c", 6.0), ("d", 5.9), ("a", 5.8)]
got = buggy_rrf([dense, sparse], top=1)
check("b2_rrf", got == ["a"], f"top result {got}; 'a' is 1st and 3rd, 'c' is 3rd and 1st, so a tie broken by id gives 'a'")

from b3_length import BuggyBM25 as B3
toy = [{"id": "short#0", "doc": "x", "text": "vpn error", "team": "t", "audience": "all"},
       {"id": "long#0", "doc": "y", "text": "vpn error " + "filler words here " * 20, "team": "t", "audience": "all"},
       {"id": "other#0", "doc": "z", "text": "printer paper", "team": "t", "audience": "all"}]
b3 = B3(toy)
check("b3_length", b3.score("vpn", 0) > b3.score("vpn", 1), f"short chunk {b3.score('vpn', 0):.3f} vs long chunk {b3.score('vpn', 1):.3f}; short should win")

from b4_postfilter import buggy_search_for
ranked = [{"id": f"c{i}", "audience": "staff" if i < 3 else "all"} for i in range(10)]
res = buggy_search_for(ranked, lambda c: c["audience"] == "all", k=4)
check("b4_postfilter", len(res) == 4, f"returned {len(res)} of 4 allowed results")

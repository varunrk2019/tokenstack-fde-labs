import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import discovery as D, step2_pushback as P, step3_star as S, step4_threats as T


def test_coverage_counts_areas_not_questions():
    cov, missed, pct = D.coverage(["users", "users", "users", "risk"])
    assert cov == ["users", "risk"] and pct == 25 and len(missed) == 6


def test_customer_answers_only_what_is_asked():
    c = D.load("support")
    assert D.answer(c, "Tell me about it")[0] == []
    assert D.answer(c, "How many per month?")[0] == ["volume"]


def test_spoken_seconds_at_150_wpm():
    assert P.spoken_seconds("word " * 150) == 60


def test_model_pushback_has_all_moves():
    mine = P.parse(open(os.path.join(HERE, "solutions", "pushback.md")).read())
    assert all(all(P.moves(mine[k], b).values()) for k, b in P.BANK.items())


def test_star_example_ok():
    s = S.stories(open(os.path.join(HERE, "my", "stories.md")).read())
    c = S.check(next(v for k, v in s.items() if k.startswith("Example")))
    assert not c["missing"] and 60 <= c["seconds"] <= 120 and c["i_share"] >= 0.6 and c["result_has_number"]


def test_threat_match_ignores_case():
    assert "injection" in T.score(["PROMPT INJECTION via ticket"])


def test_full_answer_finds_all_threats():
    lines = [l[2:] for l in open(os.path.join(HERE, "solutions", "threats.md")) if l.startswith("- ")]
    assert len(T.score(lines)) == 10

# tests/analysis/test_thenandnow.py: the then-and-now test (BRO-381).
import pytest

from edzio.analysis import thenandnow as tn

T, F, N = True, False, None
THEN, NOW = list("abcde"), list("xyz")


def seen(peers, year, values):
    return [tn.Seen(p, f"{year}-06-01", "2026-12-31", v, "https://archive.example/") for p, v in zip(peers, values)]


def run(then, now, helps=True, year_seen=2012):
    return tn.test(2012, 2026, peers_then=THEN, seen_then=seen(THEN, year_seen, then), peers_now=NOW,
                   seen_now=seen(NOW, 2026, now), helps=helps)


@pytest.mark.parametrize("then,now,helps,want", [
    ([T, F, F, F, F], [T, T, F], T, "ahead"),
    ([F, F, F, F, F], [T, T, F], F, "early"),
    ([F, F, F, F, F], [T, T, F], N, "unknown"),
    ([F, F, F, F, F], [T, F, F], T, "different"),
    ([T, T, F, F, F], [T, T, T], T, "of_its_time"),
    ([T, T, N, N, N], [F, F, T], T, "left_behind"),      # two are enough, whatever the unread ones hold
    ([F, F, N, N, N], [T, T, T], T, "unknown"),
    ([F, F, F, F, F], [T, N, F], T, "unknown"),
])
def test_verdicts(then, now, helps, want):
    assert run(then, now, helps)["verdict"] == want


def test_unread_peers_make_a_verdict_fragile():
    assert run([F, F, F, N, N], [T, T, T])["fragile"] is True
    assert run([F, F, F, F, F], [T, T, T])["fragile"] is False


def test_a_page_counts_only_for_its_own_year():
    r = run([F] * 5, [T, T, T], year_seen=2015)
    assert r["then"]["unread"] == 5 and r["verdict"] == "unknown"


def test_refuses():
    with pytest.raises(ValueError):
        tn.test(2012, 2026, peers_then=["a"], seen_then=seen(["b"], 2012, [T]), peers_now=NOW, seen_now=[], helps=T)
    with pytest.raises(ValueError):
        tn.test(2012, 2026, peers_then=["a"], seen_then=seen(["a", "a"], 2012, [T, F]), peers_now=NOW, seen_now=[], helps=T)
    with pytest.raises(ValueError):
        tn.Seen("a", "2020", "2019-01-01", T, "s")
    with pytest.raises(ValueError):
        tn.Seen("a", "2012", "2026-12-31", T, "")

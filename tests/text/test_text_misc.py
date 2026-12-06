# tests/text/test_text_misc.py: lemmas, clustering and pattern detection (BRO-213).
from edzio.text import nlp, patterns


def test_lemmas_and_matching():
    assert nlp.lemma_key("Pralki") == nlp.lemma_key("pralka")
    assert nlp.best_match("pralki", ["Pralki", "Lodówki"])[0] == "Pralki"
    assert nlp.best_match("telewizory", ["Pralki"], cutoff=95) is None
    labels = nlp.clusters(["pralka pralki", "pralki pralka", "telewizor tv", "tv telewizor"], k=2)
    assert labels[0] == labels[1] != labels[2] == labels[3]


def test_detect_html_patterns():
    found = patterns.detect_html('<html><body><p>Darmowa dostawa i raty 0%</p><script>x="raty"</script></body></html>')
    assert set(found.values()) <= {0, 1} and set(found) == {r["id"] for r in patterns.RULES}
    assert patterns.detect_html("<html><body></body></html>") == {r["id"]: 0 for r in patterns.RULES}
    assert patterns.inpage_js().startswith("await (async()=>")


def test_personal_sentences_stay_out_of_the_ledger():
    from edzio.text import claims as cl
    found = cl.extract("He has over 20 years of experience. Our team of over 300 professionals delivers.")
    kept = cl.drop_personal(found)
    assert kept and all("He has" not in c["sentence"] for c in kept)
    assert cl.personal("She leads quality since 2012.") and not cl.personal("The team delivered 100+ programmes.")

# tests/text/test_sanitise.py: masking before storage (BRO-210, § 10.8). No email, phone, handle, link,
# titled name or dose survives masking for any generated input, and masking is idempotent.
from hypothesis import given, settings, strategies as st

from edzio.text.sanitise import leaks, mask

WORDS = st.sampled_from(["great", "app", "reminds", "me", "daily", "Doctor", "my", "name", "is", "Anna", "dose", "and"])
EMAIL = st.from_regex(r"[a-z]{2,8}\.[a-z]{2,6}@[a-z]{2,8}\.(com|org|pl)", fullmatch=True)
PHONE = st.from_regex(r"\+?\d{2} \d{3} \d{3} \d{3}", fullmatch=True)
HANDLE = st.from_regex(r"@[a-z]{3,10}", fullmatch=True)
DOSE = st.from_regex(r"\d{1,3} ?(mg|ml|units|tablets|puffs)", fullmatch=True)
NAME = st.from_regex(r"(Dr|Mrs|Nurse)\.? [A-Z][a-z]{2,8}", fullmatch=True)
LINK = st.from_regex(r"https://[a-z]{3,8}\.com/[a-z]{1,6}", fullmatch=True)


@settings(max_examples=150)
@given(st.lists(st.one_of(WORDS, EMAIL, PHONE, HANDLE, DOSE, NAME, LINK), min_size=1, max_size=20))
def test_nothing_personal_survives(parts):
    text = " ".join(parts)
    masked = mask(text)
    assert leaks(masked) == []
    assert mask(masked) == masked


@given(st.text(max_size=200))
def test_idempotent_on_any_text(text):
    assert mask(mask(text)) == mask(text)


def test_examples():
    assert mask("Email me at jo.smith@example.com or +44 20 7946 0958, @jo_s") == "Email me at [EMAIL] or [PHONE], [HANDLE]"
    assert mask("Dr. Kowalski told me to take 20 mg twice") == "[NAME] told me to take [DOSE] twice"
    assert mask("I'm Anna and I love it") == "[NAME] and I love it"
    assert mask("") == "" and mask(None) is None


def test_a_mask_token_separates_words():
    masked = mask("Doctor aa.aa@aa.com Anna")
    assert masked == "Doctor [EMAIL] Anna" and leaks(masked) == []

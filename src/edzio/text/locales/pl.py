# src/edzio/text/locales/pl.py: Polish pack (the euro study's shop copy, BRO-201).
import re

FEATURES = {
    "address":     r"\b(ty|ciebie|cię|ci|tobie|twój|twoja|twoje|twoich|twoim|sobie|wasz\w*|państw\w*)\b",
    "imperative":  r"\b(kup|kupuj|sprawdź|zamów|odbierz|zyskaj|wybierz|dołącz|odkryj|zobacz|pobierz|skorzystaj|oszczędzaj|zapisz|weź|poznaj|przejdź|znajdź|porównaj|zarejestruj)\b",
    "promo":       r"\b(promocj\w*|rabat\w*|taniej|tanio|gratis|okazj\w*|wyprzedaż\w*|obniżk\w*|black friday|kod\w*|cashback|super ?cen\w*|hit\w*|rata?\w* 0)\b|-\s?\d{1,2}\s?%",
    "reassure":    r"\b(dostaw\w*|darmow\w*|zwrot\w*|gwarancj\w*|bezpieczn\w*|montaż\w*|wniesieni\w*|instalacj\w*|serwis\w*|ochron\w*|pewn\w*|spokoj\w*|bez obaw)\b",
    "technical":   r"\b\d+([,.]\d+)?\s?(kg|cm|mm|gb|tb|hz|w|kw|kwh|db|obr/min|cali|mpx|mah|ghz)\b|\b(inverter|inwerter\w*|procesor\w*|ram|ssd|oled|qled|4k|8k|wi-?fi|bluetooth)\b",
    "emotion":     r"\b(wyjątkow\w*|niesamowit\w*|najlepsz\w*|idealn\w*|perfekcyjn\w*|wymarzon\w*|ulubion\w*|kocha\w*|radość|magi\w*|świąteczn\w*|prezent\w*|inspir\w*)\b",
    "superlative": r"\bnaj\w{3,}",
    "community":   r"\b(opini\w*|recenzj\w*|ocen\w*|klienci|klientów|polecan\w*|bestseller\w*)\b",
}
FUNCTION_WORDS = ("i w na z do że się nie to jest o a jak po co od za ale dla tak przez czy już przy tylko lub oraz "
                  "jego jej ich może być są był było który która które także też bardzo więc gdy jeśli pod nad").split()
WORD = re.compile(r"[A-Za-zÀ-žąćęłńóśźżĄĆĘŁŃÓŚŹŻ]+")
SENT = re.compile(r"[.!?…]+\s+|\n+")
JARGON = ()

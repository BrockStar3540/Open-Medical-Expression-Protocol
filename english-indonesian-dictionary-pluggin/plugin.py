"""OMEP local language adapter for fictional teaching examples."""
from omep_dictionary import translate, about

LANGUAGE = "id"

def from_english(text):
    return translate(text, LANGUAGE, "en")

def to_english(text):
    return translate(text, "en", LANGUAGE)

def metadata():
    return about(LANGUAGE)

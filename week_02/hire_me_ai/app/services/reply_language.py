"""Check generated prose locally, before it reaches the visitor."""

import re
import unicodedata
from functools import lru_cache

from langdetect import DetectorFactory, LangDetectException
from langdetect.detector_factory import PROFILES_DIRECTORY

# Load profiles once, before requests can run concurrently.
_factory = DetectorFactory()
_factory.set_seed(0)
_factory.load_profile(PROFILES_DIRECTORY)

_LINK = re.compile(r"https?://\S+|[\w.+-]+@[\w.-]+\.\w+", re.I)
# A statistical detector alone can mistake Romanized Hindi for English,
# particularly when a sentence contains many product names.
_HINGLISH = re.compile(
    r"\b(?:hai|hain|hoon|hoga|hogi|hote|hoti|hota|tha|thi|kya|kyun|kaise|"
    r"kaun|kitne|kitna|kahan|nahi|nahin|haan|bilkul|namaste|dhanyavaad|"
    r"usne|unhone|uska|uski|uske|unka|unki|unke|aap|aapko|aapka|"
    r"kiya|kiye|karta|karti|karte|karna|banaya|banaye|banayi|banai|"
    r"sakta|sakte|sakti|liye|mein|aur|bhi|bahut|kaam|baare|baaki|"
    r"saif (?:ne|ka|ki|ke|ko)|ke (?:sath|saath|andar)|mera|meri|"
    r"maine|batao|padhai|dekhiye|dosto|shukriya|bhai|accha|achha)\b", re.I,
)
_ENGLISH = re.compile(
    r"\b(?:he|his|she|it|the|with|from|for|and|this|that|is|are|was|were|"
    r"can|you|has|have|does|did|built|used|uses|using|worked|wrote|solved|"
    r"skills|tools|projects|stack|tests|experience|contributions|into|"
    r"hello|hi|yes|no|sure|thanks|welcome)\b", re.I,
)
_WORDS = re.compile(r"[^\W\d_]+")


@lru_cache(maxsize=1)
def _profile_terms(profile: str) -> set[str]:
    return set(_WORDS.findall(profile.casefold()))


def is_english(text: str, profile: str) -> bool:
    prose = _LINK.sub(" ", text)
    if any(ch.isalpha() and "LATIN" not in unicodedata.name(ch, "") for ch in prose):
        return False
    if _HINGLISH.search(prose):
        return False

    # Names, numbers, headings and short technical lists have too little
    # linguistic signal. Avoid rejecting "Saif is available" or "Node.js, Redis".
    words = _WORDS.findall(prose)
    if not words:
        return bool(_LINK.search(text) or re.search(r"[0-9]", text))
    if len(words) <= 10 and _ENGLISH.search(prose):
        return True
    terms = _profile_terms(profile)
    if all(word.casefold() in terms or word.isupper() for word in words):
        return True
    try:
        detector = _factory.create()
        detector.append(prose)
        candidates = detector.get_probabilities()
    except LangDetectException:
        return False
    return bool(candidates) and candidates[0].lang == "en"

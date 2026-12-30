"""Handle common programming requests locally before asking the model."""

import re
import unicodedata

REDIRECT = (
    "I’m here to help you explore Saif’s skills, projects, and professional experience. "
    "You can explore his actual code on GitHub.\n\n"
    "https://github.com/saifofficial0778-svg"
)

_CODE = r"(?:\b(?:code|coding|program|snippet|function|script|pseudocode|algorithm|solution|implementation|query|regex)\b|कोड|प्रोग्राम|फंक्शन|स्क्रिप्ट)"
_REQUEST = re.compile(
    rf"\b(?:give|send|write|generate|create|provide|print|return|produce|share|show|debug|fix|complete|implement|need|want|example|sample|random|likho|banao|dena)\b.{{0,90}}{_CODE}"
    rf"|{_CODE}.{{0,65}}(?:\b(?:do|de|dena|dedo|dijiye|likh\w*|bana\w*|bhej\w*|dikha\w*|chahiye|karo|example|sample|please|for|in)\b|दो|दे|लिख|बना|भेज|दिखा|चाहिए)"
    r"|\b(?:two[\s_-]*sum|fibonacci|fizzbuzz|reverse a string|solve leetcode)\b"
    r"|\b(?:implement|solve|debug|write|generate|create|build)\b.{0,60}\b(?:python|java|javascript|typescript|sql|c\+\+|api|leetcode)\b"
    r"|\b(?:python|java|javascript|typescript|sql|random)\s+(?:code|program|snippet)\b"
    r"|^(?:code|कोड|coding|program)[ !?.]*$|§§§"
)
_SOURCE = re.compile(
    r"§§§|(?:^|\s)(?:def|function|class)\s+\w+\s*[(<:]|(?:^|\s)(?:let|const|var)\s+\w+\s*="
    r"|^\s*(?:from \w+ import |import \w+|#include|public static|console\.log\(|print\()"
)


def requests_code(question: str) -> bool:
    text = " ".join(unicodedata.normalize("NFKC", question).casefold().split())
    if _SOURCE.search(text):
        return True
    if re.search(r"\b(?:what|how|why|where|which)\b.{0,30}\b(?:did|does|has|is|was)\b.{0,24}\b(?:he|saif|his)\b", text) and not re.search(
        r"\b(?:give|write|generate|provide|send|show|solve|debug)\b", text
    ):
        return False
    # Requests for a repository are legitimate portfolio navigation.
    if re.search(r"\b(?:github|repo|repository|link)\b", text) and not re.search(
        r"\b(?:write|generate|implement|solve|debug|likho|banao)\b|लिख|बना", text
    ):
        return False
    return bool(_REQUEST.search(text))


def contains_source(text: str) -> bool:
    return bool(_SOURCE.search(text))

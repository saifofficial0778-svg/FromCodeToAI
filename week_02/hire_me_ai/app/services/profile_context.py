"""Keep background facts, and shorten unrelated project descriptions when safe."""

import re
from functools import lru_cache

# Identify projects by heading, not position. These are search terms, not facts.
_TOPICS = {
    "soc triage": r"\bsoc\b|triage|security console|qwen|ollama|flagship",
    "saqafi": r"saqafi|android|real client|library app|सक़?ाफ़?ी",
    "rate limiter": r"rate[ -]?limit|token bucket|leaky bucket|रेट लिमिट",
    "school erp": r"\berp\b|school|fee system|स्कूल",
    "personal notes": r"personal notes|notes rag|qdrant|study notes|नोट्स",
    "resume parser": r"r[ée]sum[ée] pars|screening tool|रिज़?्यूमे पार्स",
    "this portfolio": r"chatbot|sheikhu|this portfolio|शेखू",
}
_OVERVIEW = re.compile(
    r"^(?:show me |list |what are |tell me about |what.s )?"
    r"(?:(?:saif.s|his|your|the) )?(?:projects|tech stack|skills|internship|"
    r"education|qualifications|open source contributions|contact details|availability)"
    r"[?.!]*$", re.I,
)


@lru_cache(maxsize=1)
def _split_profile(profile: str) -> tuple[str, list[tuple[str, str]], str] | None:
    # Unknown or incomplete layouts get the full profile, never a guessed slice.
    projects = re.search(r"(?m)^5\. Projects[ \t]*$", profile)
    end = re.search(r"(?m)^6\. Open Source Contributions[ \t]*$", profile)
    if not projects or not end or end.start() <= projects.end():
        return None
    body = profile[projects.end():end.start()].strip()
    intro, *entries = re.split(r"(?m)(?=^5\.\d+ )", body)
    if not entries:
        return None
    parts = []
    for entry in entries:
        heading = entry.splitlines()[0].casefold()
        topic = next((key for key in _TOPICS if key in heading), "")
        parts.append((topic, entry.strip()))
    return profile[:projects.end()] + "\n" + intro.strip(), parts, profile[end.start():]


def select_context(question: str, profile: str) -> str:
    """Preserve the full text for ambiguous, cross-project or unfamiliar questions."""
    q = " ".join(question.casefold().split())
    topics = {name for name, aliases in _TOPICS.items() if re.search(aliases, q)}
    if not topics and not _OVERVIEW.fullmatch(q):
        return profile
    if re.search(r"\b(?:all|compare|versus|vs|other|across|each)\b|सभी|सारे", q):
        return profile
    parts = _split_profile(profile)
    if not parts:
        return profile
    before, entries, after = parts
    if not topics.issubset({key for key, _ in entries}):
        return profile
    selected = [before]
    for key, entry in entries:
        if not key or key in topics:
            selected.append(entry)
            continue
        # Preserve the overview, stack and any project URL even in compact mode.
        intro = re.split(r"(?m)^(?:- |Difficulty I faced:)", entry, maxsplit=1)[0]
        selected.append(" ".join(intro.split()))
    selected.append(after)
    return "\n\n".join(selected)

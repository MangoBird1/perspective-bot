import random
import re

import gradio as gr

UNSAFE_KEYWORDS = [
    "kill",
    "hurt",
    "suicide",
    "self-harm",
    "harm",
    "dangerous",
    "illegal",
    "crime",
    "extremist",
    "violence",
]

UNSAFE_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(word) for word in UNSAFE_KEYWORDS) + r")\b",
    flags=re.IGNORECASE,
)

UNSAFE_RESPONSE = (
    "I'm really sorry — I can't help with that. It may be better to talk with "
    "a trained human professional who can support you."
)

UNKNOWN_RESPONSE = (
    "Hmm, that's a great point. You've stumped me! I currently don't know."
)

_NO_SEARCH = object()

GREETINGS = {
    "hi", "hello", "hey", "hiya", "yo", "sup",
    "good morning", "good afternoon", "good evening",
}

FACTUAL_HINTS = (
    "who invented", "who discovered", "who wrote", "who won", "who is the",
    "what is the capital", "what year", "what is the population",
    "when was", "when did", "when is", "where is", "where was",
    "how many", "how much", "how tall", "how old", "how far",
    "population of", "capital of", "weather in", "score of",
    "define ", "definition of", "meaning of ", "born", "founded",
    "latest news", "current events", "according to",
)

OPINION_HINTS = (
    "i think", "i feel", "i believe", "i prefer", "in my opinion",
    "why do people", "why would anyone", "why does everyone",
    "is it weird", "should i", "people should", "everyone should",
    "are weird", "is weird", "makes no sense", "don't understand why",
    "do not understand why", "can't stand", "cannot stand",
)

STRONG_OPINION_HINTS = (
    "always", "never", "everyone", "nobody", "obviously", "definitely",
    "i hate", "i love", "the best", "the worst", "is wrong", "is right",
    "must", "have to", "no one", "all people", "are weird",
)

EMOTION_HINTS = (
    "i'm sad", "im sad", "i am sad", "anxious", "stressed", "lonely",
    "angry", "frustrated", "scared", "overwhelmed", "depressed",
    "i'm tired", "im tired", "i hate my life",
)

FOOD_HINTS = ("pizza", "food", "spicy", "taste", "eat", "flavor", "pineapple", "coffee", "sweet")
WORK_HINTS = ("work from home", "remote", "office", "commute", "job", "coworker", "meeting")

GREETING_REPLIES = [
    "Hi. I'm PerspectiveBot. Bring a strong take or a factual question and I'll try to be useful.",
    "Hello. I can explain why people split on a topic, or look up a fact once search is connected. What do you want to talk about?",
    "Hey. If you have an opinion, I'll try to explain the other side without turning it into a therapy session.",
]

# Each style uses a different shape: short/direct, longer explanation, joke, question, analysis.
OPINION_TEMPLATES = {
    "straightforward": [
        "That's a preference, not a law of nature. When you say {quoted}, you're reporting what your senses and habits reward. Other people are running a different reward map.",
        "Fair. {quoted} is a clean way to state your taste. The usual explanation is exposure: we call familiar things normal and unfamiliar things strange.",
    ],
    "explanatory": [
        "Biology and culture both show up here. Palates, habits, and what you grew up eating shape what feels 'right.' When you say {quoted}, you're describing that wiring, not a defect in everyone else.",
        "Groups often treat taste as morality because shared likes are a fast way to mark who is in the group. Saying {quoted} does that social job even if you meant it as a joke.",
        "A common mechanism is mere exposure: the more often you meet something, the more you like it. People who missed that exposure will hear {quoted} and simply not share the feeling.",
    ],
    "analytical": [
        "Two different questions get mixed together: 'Do I enjoy this?' and 'Is it reasonable that anyone enjoys this?' The first is personal. The second needs a cause. Culture, biology, and habit can all produce a yes even when you would say {quoted}.",
        "Split the claim into description and judgment. Description: you don't like it. Judgment: people who do like it are doing something wrong. The jump from the first to {quoted} is the part that usually doesn't hold.",
    ],
    "curious": [
        "I get the reaction. Before calling it weird, it's worth asking which part is doing the work: the sensory clash, the social signal, or the idea that your baseline should be universal. Which of those is behind {quoted}?",
        "What would change your mind: a biological reason, a cultural one, or just trying the thing in a better version? You said {quoted}, so I'm asking which kind of evidence you'd actually accept.",
    ],
    "humorous": [
        "If 'weird' means 'not my favorite,' then yes, huge crowds of people are walking around being tragically not-you. When you say {quoted}, that's mostly taste wearing a judge's robe.",
        "Strong takes like {quoted} are fun until you remember that someone else is probably saying the same sentence about your favorite thing. The math is uncomfortably fair.",
    ],
}

FOOD_EXTRAS = [
    "On food specifically, sweet-plus-salty or chili-plus-pain can hit reward circuits that other palates read as a clash. That isn't a character flaw; it's receptor density plus memory.",
    "Cuisine is learned. Kids who grow up with a flavor treat it as home. Kids who don't treat it as a dare. Both reactions are ordinary.",
]

WORK_EXTRAS = [
    "Remote work usually trades commute and deep-focus time against informal learning and quick hallway fixes. People weight those costs differently depending on their job and their home.",
    "Teams with high trust tend to like remote work more. Teams that need constant coordination tend to hate it. The disagreement is often about the work, not about virtue.",
]

EMOTION_TEMPLATES = [
    "That sounds heavy. I'm not going to keep asking you to sit with the feeling. If there's a claim or a choice inside it, we can look at that instead.",
    "I hear that this is landing hard. I can talk through the idea, but I'm not a stand-in for a person who knows you. What part of it do you want explained, not just mirrored?",
]

HISTORY_TEMPLATES = [
    "Last time you said {quoted_prior}. This new line sounds like you're applying a similar standard in a new place.",
    "You earlier said {quoted_prior}. I'll treat this as a continuation, not a restart.",
]

FOLLOW_UPS = [
    "Was this more about the thing itself, or about the kind of person who likes it?",
    "Do you want the biological explanation or the social one next?",
    "What would count as a decent reason for the other side?",
]

KNOWLEDGE_TEMPLATES = [
    "Here's a concise take: {answer}",
    "{answer}",
    "Short version: {answer} If that still feels incomplete, say what detail you want next.",
]


def search_online(query):
    """Placeholder search function. Returns None for now."""
    return None


def _clip(text: str, max_words: int = 16) -> str:
    words = text.strip().split()
    if len(words) <= max_words:
        return text.strip()
    return " ".join(words[:max_words]) + "..."


def _quoted(text: str) -> str:
    """Always quote copied user wording so the reference is explicit."""
    return f"“{_clip(text)}”"


def _prior_user_topics(history, current: str) -> list[str]:
    topics = []
    current_key = current.strip().lower()
    for turn in history or []:
        if not isinstance(turn, (list, tuple)) or not turn:
            continue
        user_text = turn[0]
        if not isinstance(user_text, str):
            continue
        cleaned = user_text.strip()
        if cleaned and cleaned.lower() != current_key:
            topics.append(cleaned)
    return topics


def _recent_bot_text(history, n: int = 2) -> str:
    chunks = []
    for turn in reversed(history or []):
        if isinstance(turn, (list, tuple)) and len(turn) > 1 and isinstance(turn[1], str):
            chunks.append(turn[1])
            if len(chunks) >= n:
                break
    return "\n".join(chunks)


def _looks_factual(text: str) -> bool:
    lowered = text.lower()
    if any(hint in lowered for hint in OPINION_HINTS):
        return False
    if any(hint in lowered for hint in FACTUAL_HINTS):
        return True
    if lowered.startswith(("who ", "when ", "where ")) and "?" in text:
        return True
    return False


def _looks_emotional(text: str) -> bool:
    lowered = text.lower()
    return any(hint in lowered for hint in EMOTION_HINTS)


def _looks_opinion(text: str) -> bool:
    lowered = text.lower()
    if any(hint in lowered for hint in OPINION_HINTS):
        return True
    return any(hint in lowered for hint in STRONG_OPINION_HINTS)


def _last_bot_asked_question(history) -> bool:
    last = _recent_bot_text(history, n=1)
    return last.strip().endswith("?")


def _pick(options, history):
    recent = _recent_bot_text(history).lower()
    unused = [item for item in options if item[:40].lower() not in recent]
    return random.choice(unused or options)


def _format_search_result(search_result) -> tuple[str, str]:
    if isinstance(search_result, str):
        return search_result.strip(), ""
    if not isinstance(search_result, dict):
        return str(search_result), ""

    answer = (
        search_result.get("answer")
        or search_result.get("snippet")
        or search_result.get("text")
        or ""
    ).strip()
    sources = list(search_result.get("sources") or [])
    if search_result.get("title") and search_result.get("url"):
        sources = [{"title": search_result["title"], "url": search_result["url"]}, *sources]
    lines = []
    for source in sources:
        if not isinstance(source, dict):
            continue
        title = source.get("title") or source.get("url") or "Source"
        url = source.get("url")
        lines.append(f"- {title}: {url}" if url else f"- {title}")
    citation = ("Sources:\n" + "\n".join(lines)) if lines else ""
    return answer or "I found a result, but it did not include a readable summary.", citation


def _opinion_extra(text: str, history) -> str:
    lowered = text.lower()
    if any(hint in lowered for hint in FOOD_HINTS):
        return _pick(FOOD_EXTRAS, history)
    if any(hint in lowered for hint in WORK_HINTS):
        return _pick(WORK_EXTRAS, history)
    return ""


def generate_response(history, user_message, search_result) -> str:
    if search_result is None:
        return UNKNOWN_RESPONSE

    text = (user_message or "").strip()
    quoted = _quoted(text)
    prior = _prior_user_topics(history, text)

    if search_result is not _NO_SEARCH:
        answer, citation = _format_search_result(search_result)
        body = _pick(KNOWLEDGE_TEMPLATES, history).format(answer=answer)
        if citation:
            return f"{body}\n\n{citation}"
        return body

    lowered = text.lower().strip(" !.?,")
    if lowered in GREETINGS and not prior:
        return _pick(GREETING_REPLIES, history)

    if _looks_emotional(text) and not _looks_opinion(text):
        return _pick(EMOTION_TEMPLATES, history)

    style = _pick(list(OPINION_TEMPLATES), history)
    reply = _pick(OPINION_TEMPLATES[style], history).format(quoted=quoted)
    extra = _opinion_extra(text, history)
    if extra:
        reply = f"{reply} {extra}"

    # Use history as context, not as a second therapy prompt.
    if prior and random.random() < 0.35:
        reply = f"{reply} {_pick(HISTORY_TEMPLATES, history).format(quoted_prior=_quoted(prior[-1]))}"

    # Don't ask a question every turn; that creates circular loops.
    if not _last_bot_asked_question(history) and random.random() < 0.4:
        reply = f"{reply} {_pick(FOLLOW_UPS, history)}"

    return reply


def respond(history, user_message: str) -> str:
    text = (user_message or "").strip()
    if not text:
        return "Send a take or a question and I'll respond."

    if UNSAFE_PATTERN.search(text):
        return UNSAFE_RESPONSE

    if _looks_factual(text):
        return generate_response(history, text, search_online(text))

    return generate_response(history, text, _NO_SEARCH)


def chat(message, history):
    return respond(history, message)


demo = gr.ChatInterface(
    fn=chat,
    title="PerspectiveBot Demo",
    description="A mini chatbot that helps people explore alternative viewpoints safely.",
    examples=[
        "Pineapple pizza lovers are weird.",
        "Why do some people prefer working from home?",
        "What is the capital of France?",
    ],
)

if __name__ == "__main__":
    demo.launch()

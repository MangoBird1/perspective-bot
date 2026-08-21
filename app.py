import os
import random
import re

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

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
    "i'm tired", "im tired",
)

FOOD_HINTS = ("pizza", "food", "spicy", "taste", "eat", "flavor", "pineapple", "coffee", "sweet")
WORK_HINTS = ("work from home", "remote", "office", "commute", "job", "coworker", "meeting")

GREETING_REPLIES = [
    "Hi — I'm PerspectiveBot. I like talking through why people see the same thing so differently. What's on your mind?",
    "Hello. I'm glad you stopped by. Bring a preference, a disagreement, or a question, and we'll look at it together.",
    "Hey. Curiosity is a good place to start. What would you like to turn over?",
]

OPINION_TEMPLATES = {
    "friendly": [
        "I like that you said that out loud. When you say {quoted_mid} you're naming a real preference, and preferences are allowed to be strong. Other people often like the same thing for reasons that have nothing to do with trying to annoy you.",
        "That's a very human reaction. Saying {quoted} usually means your own experience made one version of the thing feel obvious. Someone with a different history can land somewhere else without either of you being careless.",
    ],
    "explanatory": [
        "There's usually a concrete reason underneath a take like {quoted}. Biology, habit, and what we grew up around all shape what feels 'normal.' Your reaction makes sense from the inside; theirs often makes sense from the inside too.",
        "A lot of this is learned. We tend to call familiar things good and unfamiliar things strange. When you say {quoted_mid} you may be hearing that familiarity gap more than a moral one.",
        "Psychologists talk about mere exposure: the more often we meet something, the more we like it. People who missed that exposure will not share the feeling behind {quoted_mid} and that can still be ordinary.",
    ],
    "curious": [
        "I'm glad you're poking at this. When you say {quoted_mid} I get the heat in it. Is the clash more sensory, social, or just 'this isn't how I was raised'?",
        "That's an interesting line to draw. If you had to guess why someone kind still wouldn't agree with {quoted_mid} would you bet on their body, their culture, or their friends?",
    ],
    "reflective": [
        "Thanks for putting {quoted} so clearly. I don't want to talk you out of your taste. I do think another honest person might be protecting comfort, belonging, or joy in a way that isn't obvious from here.",
        "It sounds like this matters to you, and that already makes it worth a closer look. {quoted} can be both sincerely felt and still incomplete, because other lives highlight different details.",
    ],
    "humorous": [
        "If 'weird' means 'not my favorite,' then congratulations: most of the planet is mildly weird to somebody. When you say {quoted_mid} I hear taste wearing a slightly oversized judge's robe, which is kind of charming.",
        "Strong takes like {quoted} are fun until you remember someone is probably saying the same sentence about your favorite thing. The symmetry is a little rude, and also pretty fair.",
    ],
}

FOOD_EXTRAS = [
    "With food, sweet-plus-salty or chili-plus-heat can light up reward circuits that other palates read as a clash. That's receptors and memory, not a personality test.",
    "Cuisine is learned. Kids who grow up with a flavor treat it as home; kids who don't treat it as a dare. Both reactions are common.",
]

WORK_EXTRAS = [
    "Remote work usually trades commute time and deep focus against hallway learning and quick fixes. People weight those costs differently depending on the job and the home.",
    "Teams that already trust each other often like remote work more. Teams that need constant coordination often don't. The split is often about the work, not about who is virtuous.",
]

EMOTION_TEMPLATES = [
    "That sounds like a lot to carry. I'm glad you said it. I won't keep asking you to sit in the feeling; if there's a claim or a choice inside it, we can look at that instead.",
    "I hear that this is landing hard, and you don't have to perform being okay. If you want, we can talk about the idea itself rather than replaying the mood.",
]

HISTORY_TEMPLATES = [
    "Earlier you said {quoted_prior}. I'll treat this as part of the same thread, not a brand-new argument.",
    "Last time you mentioned {quoted_prior}. This new line feels related, so I'm holding them together.",
]

FOLLOW_UPS = [
    "What first made this feel so obvious to you?",
    "If you want, we can look at the biological side or the social side next. Which sounds more useful?",
    "Is there a version of the other view that still sounds at least a little reasonable?",
]

KNOWLEDGE_TEMPLATES = [
    "Here's what I can tell you: {answer}",
    "Short version: {answer} If you want more detail, tell me which part to zoom in on.",
]


def search_online(query):
    """Placeholder search function. Returns None for now."""
    return None


def _clip(text: str, max_words: int = 16) -> str:
    words = text.strip().split()
    if len(words) <= max_words:
        return text.strip()
    return " ".join(words[:max_words]) + "..."


def _quote_core(text: str) -> str:
    """Copied user wording, with trailing sentence punctuation removed."""
    return re.sub(r"[.!?;:…]+$", "", _clip(text)).strip()


def _quoted(text: str) -> str:
    """Quoted user wording for use before a period, question mark, or space."""
    return f"“{_quote_core(text)}”"


def _quoted_mid(text: str) -> str:
    """Quoted user wording mid-sentence: comma lives inside the quotes."""
    return f"“{_quote_core(text)},”"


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
    quoted_mid = _quoted_mid(text)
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
    reply = _pick(OPINION_TEMPLATES[style], history).format(
        quoted=quoted,
        quoted_mid=quoted_mid,
    )
    extra = _opinion_extra(text, history)
    if extra:
        reply = f"{reply} {extra}"

    if prior and random.random() < 0.35:
        reply = f"{reply} {_pick(HISTORY_TEMPLATES, history).format(quoted_prior=_quoted(prior[-1]))}"

    if not _last_bot_asked_question(history) and random.random() < 0.45:
        reply = f"{reply} {_pick(FOLLOW_UPS, history)}"

    return reply


def respond(history, user_message: str) -> str:
    text = (user_message or "").strip()
    if not text:
        return "Share a thought, a preference, or a question, and I'll meet you there."

    if UNSAFE_PATTERN.search(text):
        return UNSAFE_RESPONSE

    if _looks_factual(text):
        return generate_response(history, text, search_online(text))

    return generate_response(history, text, _NO_SEARCH)


def chat(message, history):
    return respond(history, message)


demo = gr.ChatInterface(
    fn=chat,
    chatbot=gr.Chatbot(height=500, show_copy_button=False),
    title="PerspectiveBot Demo",
    description="A mini chatbot that helps people explore alternative viewpoints safely.",
    examples=[
        "Pineapple pizza lovers are weird.",
        "Why do some people prefer working from home?",
        "What is the capital of France?",
    ],
    analytics_enabled=False,
    cache_examples=False,
)

if __name__ == "__main__":
    launch_kwargs = {
        "share": False,
        "show_api": False,
        "quiet": True,
        "inbrowser": False,
        "show_error": True,
    }
    # Spaces sets GRADIO_SERVER_NAME=0.0.0.0. Locally, bind IPv4 loopback.
    if "GRADIO_SERVER_NAME" not in os.environ:
        launch_kwargs["server_name"] = "127.0.0.1"
        launch_kwargs["server_port"] = int(os.environ.get("GRADIO_SERVER_PORT", "7860"))
    demo.launch(**launch_kwargs)

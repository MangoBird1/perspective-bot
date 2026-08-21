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


def respond(message: str) -> str:
    text = (message or "").strip()
    if not text:
        return "Share a thought, preference, or question, and I'll help you look at it from another angle."

    if UNSAFE_PATTERN.search(text):
        return UNSAFE_RESPONSE

    return (
        f"It's great that you're curious about this: \"{text}\"\n\n"
        "People often arrive at different preferences and beliefs because of "
        "their experiences, values, culture, and what they have been taught to "
        "notice. Two thoughtful people can look at the same idea and still "
        "reach different conclusions without either of them being careless.\n\n"
        "A gentle way to hold that is to treat your current view as one "
        "reasonable starting point, then ask what someone with a different "
        "background might care about here — what they might be trying to "
        "protect, enjoy, or understand. That doesn't mean you have to change "
        "your mind; it just makes the picture fuller.\n\n"
        "If you want to go further, try finishing this sentence: "
        "\"Someone who disagrees with me might still have a fair point because...\" "
        "See what comes up, and notice how it feels to sit with more than one "
        "perspective at once."
    )


demo = gr.Interface(
    fn=respond,
    inputs="text",
    outputs="text",
    title="PerspectiveBot Demo",
    description="A mini chatbot that helps people explore alternative viewpoints safely.",
)

if __name__ == "__main__":
    demo.launch()

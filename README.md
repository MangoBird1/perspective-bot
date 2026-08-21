# PerspectiveBot

PerspectiveBot is a warm, multi-turn Gradio chatbot that helps people explore
why others see things differently. It keeps short-term memory in the session,
quotes the user's wording when it restates it, and can later use a search hook
for facts.

## Features

- Multi-turn session memory (not saved to disk)
- Warm, supportive, paragraph-style replies with gentle encouragement and kind follow-up questions
- Quoted references whenever the bot repeats the user's wording
- Trailing punctuation is stripped from quoted user text so the bot's sentence still reads cleanly
- Real explanations (biology, culture, psychology, preference) instead of looping reflection
- A `search_online()` hook for factual questions and “tell me more” follow-ups (returns None until you connect an API)
- A keyword safety check for harm, violence, or illegal activity

## How the chatbot works

1. Each browser session keeps chat history and passes it into `respond()`.
2. Unsafe messages get a fixed safety reply.
3. Factual questions call `search_online()`. Data is summarized and cited when sources exist. `None` produces: "Hmm, that's a great point. You've stumped me! I currently don't know." Follow-ups like “tell me more” or “how does that work?” also call search, using the last topic in the session as the query.
4. Opinions get a warm acknowledgment, an explanation, gentle encouragement, and sometimes a kind follow-up such as “Would you like to explore this some more?”
5. If the bot restates your words, those words appear in quotation marks. Trailing `.` `!` `?` is removed, and a comma is placed inside the quotes when the quote sits mid-sentence.

## Connect `search_online()` to a real API

Edit `search_online()` in `app.py`. Keep the function name and return either a
string or a dict such as `{"answer": "...", "sources": [{"title": "...", "url": "..."}]}`.
You can call Bing, Google, or another search API there. Until that is wired, factual questions use the "stumped me" fallback.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Then open the local Gradio URL printed in the terminal (usually `http://127.0.0.1:7860`).
Analytics are disabled so the first browser load stays local and light.

Optional: create a virtual environment first:

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```

## Deploy on Hugging Face Spaces

1. Create a new Space at [huggingface.co/spaces](https://huggingface.co/spaces).
2. Select **Gradio** as the SDK.
3. Connect this GitHub repository.

Hugging Face will install `requirements.txt` and launch `app.py` from the
repository root. No extra nested folders or build config are required.

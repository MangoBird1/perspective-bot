# PerspectiveBot

PerspectiveBot is a multi-turn Gradio chatbot that explains why people
disagree. It keeps short-term memory in the session, varies tone and
sentence shape, and can later use a search hook for facts.

## Features

- Multi-turn session memory (not saved to disk)
- Varied styles: straightforward, explanatory, analytical, curious, humorous
- Quoted references whenever the bot repeats the user's wording
- Real explanations (biology, culture, psychology, preference) instead of looping reflection
- A `search_online()` hook for factual questions (returns None until you connect an API)
- A keyword safety check for harm, violence, or illegal activity

## How the chatbot works

1. Each browser session keeps chat history and passes it into `respond()`.
2. Unsafe messages get a fixed safety reply.
3. Factual questions call `search_online()`. Data is summarized and cited when sources exist. `None` produces: "Hmm, that's a great point. You've stumped me! I currently don't know."
4. Opinions get an acknowledgment, an explanation, and only sometimes a follow-up question.
5. If the bot restates your words, those words appear in quotation marks.

## Connect `search_online()` to a real API

Edit `search_online()` in `app.py`. Return a string or a dict such as
`{"answer": "...", "sources": [{"title": "...", "url": "..."}]}`.
You can call Bing, Google, Wikipedia, or another API there.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Then open the local Gradio URL printed in the terminal (usually `http://127.0.0.1:7860`).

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

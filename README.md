# PerspectiveBot

PerspectiveBot is a small Gradio chatbot that helps people explore alternative
viewpoints in a calm, non-judgmental way. It is designed to run locally with a
single command and to deploy on Hugging Face Spaces.

## Features

- Simple text-in, text-out chat interface
- A keyword safety check that declines requests involving harm, violence, or illegal activity
- Perspective-expanding replies that affirm curiosity, explain why people differ, and invite reflection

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

# Deploying the SnapDetail demo

A free, always-on demo on **Hugging Face Spaces** (Docker). No OpenAI key
required — the app falls back to offline template copy, so hosting is free.

## Steps

1. Create a Hugging Face account (free): https://huggingface.co/join
2. **New Space** → SDK **Docker** → **Blank** template. Name it `snapdetail`.
3. Add the two files from `deploy/huggingface/` in this repo to the Space:
   - `Dockerfile`
   - `README.md` (keep its YAML header — it configures the Space)
4. The Space builds automatically and goes live at
   `https://huggingface.co/spaces/<your-username>/snapdetail`.

The Dockerfile clones this repo at build time, installs Korean (Noto CJK) and
Latin fonts, and serves the Flask app on port 7860.

## Alternative: Render

Render deploys straight from this GitHub repo as a Web Service
(build: `pip install -r requirements.txt`, start: `python app.py`). The free
tier sleeps after inactivity, so the first load is slow.

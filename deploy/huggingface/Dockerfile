# SnapDetail — Hugging Face Spaces (Docker SDK) deployment.
# Builds a free, always-on demo. No OpenAI key needed: the app falls back to
# offline template copy, so the hosted demo costs nothing to run.
FROM python:3.12-slim

# git to fetch the source; Noto CJK for Korean glyphs; DejaVu for Latin.
RUN apt-get update && apt-get install -y --no-install-recommends \
        git fonts-noto-cjk fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN git clone --depth 1 https://github.com/heetae-blip/snapdetail.git .
RUN pip install --no-cache-dir -r requirements.txt \
    && mkdir -p static/runs && chmod -R 777 static

ENV PORT=7860
EXPOSE 7860
CMD ["python", "app.py"]

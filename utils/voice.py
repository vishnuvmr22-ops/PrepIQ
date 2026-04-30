"""
utils/voice.py — gTTS text-to-speech
"""
import os
import tempfile

def question_to_audio(text: str):
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang="en", slow=False)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tts.save(tmp.name)
            path = tmp.name
        with open(path, "rb") as f:
            data = f.read()
        os.unlink(path)
        return data
    except Exception:
        return None
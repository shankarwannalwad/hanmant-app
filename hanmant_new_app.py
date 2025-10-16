import os
import asyncio
from flask import Flask, request, render_template_string, send_file
import edge_tts

# ---------------- Voices ----------------
VOICES = {
    "Hindi Female (Swara)": "hi-IN-SwaraNeural",
    "Hindi Male (Madhur)": "hi-IN-MadhurNeural",
    "English Female (Priya, Indian Accent)": "en-IN-PriyaNeural",
    "English Male (Ravi, Indian Accent)": "en-IN-RaviNeural",
}

MAX_CHARS = 3000       # Max chunk size for TTS
AVG_CHARS_PER_SEC = 15 # Avg chars per second for speech

# ---------------- Functions ----------------
def split_text(text, max_len=MAX_CHARS):
    parts, buf = [], ""
    for word in text.split():
        if len(buf) + len(word) + 1 > max_len:
            parts.append(buf.strip())
            buf = word
        else:
            buf += " " + word
    if buf.strip():
        parts.append(buf.strip())
    return parts

async def synthesize(text, save_path, voice, rate_percent):
    rate_str = f"{rate_percent:+.0f}%"
    chunks = split_text(text)
    with open(save_path, "wb") as f:
        pass
    for chunk in chunks:
        communicate = edge_tts.Communicate(chunk, voice=voice, rate=rate_str)
        async for event in communicate.stream():
            if event["type"] == "audio":
                with open(save_path, "ab") as f:
                    f.write(event["data"])

def run_tts(text, voice, target_sec, save_path="output.mp3"):
    total_chars = len(text)
    normal_sec = total_chars / AVG_CHARS_PER_SEC
    rate_percent = ((normal_sec / target_sec) * 100) - 100
    if rate_percent < -50: rate_percent = -50
    if rate_percent > 200: rate_percent = 200
    asyncio.run(synthesize(text, save_path, voice, rate_percent))
    return save_path

# ---------------- Flask App ----------------
app = Flask(__name__)

# Simple HTML template
HTML_TEMPLATE = """
<!doctype html>
<html>
<head>
<title>Text to Speech</title>
<style>
body { background-color: #d4f1c5; font-family: Arial, sans-serif; text-align:center; padding:30px; }
textarea { width: 80%; height: 200px; font-size:16px; }
input, select, button { font-size:16px; padding:5px; margin:5px; }
</style>
</head>
<body>
<h1>Text to Speech with Indian Voices</h1>
<form method="POST" action="/synthesize">
<textarea name="text" placeholder="Paste your text here..." required>{{ text }}</textarea><br>
<select name="voice">
  {% for v in voices %}
  <option value="{{ v }}" {% if voice==v %}selected{% endif %}>{{ v }}</option>
  {% endfor %}
</select><br>
Target Duration (seconds): <input type="number" name="duration" value="{{ duration }}" min="1"><br>
<button type="submit">Convert to Speech</button>
</form>
{% if mp3_url %}
<p>✅ Audio ready: <a href="{{ mp3_url }}">Download MP3</a></p>
{% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_TEMPLATE, voices=VOICES.keys(), text="", voice="Hindi Female (Swara)", duration=60, mp3_url=None)

@app.route("/synthesize", methods=["POST"])
def synthesize_route():
    text = request.form["text"]
    voice_label = request.form["voice"]
    target_sec = float(request.form.get("duration", 60))
    voice = VOICES[voice_label]
    
    output_file = "output.mp3"
    run_tts(text, voice, target_sec, save_path=output_file)
    
    return render_template_string(
        HTML_TEMPLATE,
        voices=VOICES.keys(),
        text=text,
        voice=voice_label,
        duration=int(target_sec),
        mp3_url="/download"
    )

@app.route("/download", methods=["GET"])
def download_file():
    return send_file("output.mp3", as_attachment=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
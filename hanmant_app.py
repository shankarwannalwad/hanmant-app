import asyncio
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import edge_tts

# ---------------- Voices ----------------
VOICES = {
    "Hindi Female (Swara)": "hi-IN-SwaraNeural",
    "Hindi Male (Madhur)": "hi-IN-MadhurNeural",
    "English Female (Priya, Indian Accent)": "en-IN-PriyaNeural",
    "English Male (Ravi, Indian Accent)": "en-IN-RaviNeural",
}

MAX_CHARS = 3000       # Max chunk size for TTS
MAX_INPUT = 300000     # Max characters allowed in text
AVG_CHARS_PER_SEC = 15 # Avg chars per second for speech

# ---------------- Functions ----------------
def split_text(text, max_len=MAX_CHARS):
    """Split text into chunks for TTS processing."""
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

async def synthesize(text, save_path, voice, rate_percent, progress_callback=None):
    """Generate TTS audio asynchronously."""
    rate_str = f"{rate_percent:+.0f}%"
    chunks = split_text(text)

    # Reset file
    with open(save_path, "wb") as f:
        pass

    total = len(chunks)
    for i, chunk in enumerate(chunks, start=1):
        communicate = edge_tts.Communicate(chunk, voice=voice, rate=rate_str)
        async for event in communicate.stream():
            if event["type"] == "audio":
                with open(save_path, "ab") as f:
                    f.write(event["data"])
        # Update progress
        if progress_callback:
            progress_callback(int((i / total) * 100))

    messagebox.showinfo("Success", f"✅ Audio saved:\n{save_path}")

def run_tts_thread(text, save_path, voice, rate_percent, update_progress):
    """Run async TTS in a separate thread."""
    asyncio.run(synthesize(text, save_path, voice, rate_percent, progress_callback=update_progress))

def run_tts():
    """Handler for Convert to Speech button."""
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("Error", "Please paste or type text.")
        return
    if len(text) > MAX_INPUT:
        messagebox.showerror("Too Long", f"Text exceeds {MAX_INPUT} characters. Please shorten it.")
        return

    voice_label = voice_var.get()
    voice = VOICES[voice_label]

    try:
        target_sec = float(duration_var.get())
        if target_sec <= 0:
            raise ValueError
    except:
        messagebox.showerror("Invalid", "Please enter a valid target duration in seconds.")
        return

    total_chars = len(text)
    normal_sec = total_chars / AVG_CHARS_PER_SEC
    rate_percent = ((normal_sec / target_sec) * 100) - 100
    if rate_percent < -50: rate_percent = -50
    if rate_percent > 200: rate_percent = 200

    if rate_percent > 150:
        messagebox.showwarning("Warning", "⚠️ Target duration is very short. Audio may sound very fast.")
    elif rate_percent < -40:
        messagebox.showwarning("Warning", "⚠️ Target duration is very long. Audio may sound very slow.")

    save_path = filedialog.asksaveasfilename(
        defaultextension=".mp3",
        filetypes=[("MP3 files", "*.mp3")],
        initialdir=r"C:\Users\hp\Desktop\hindi",
        title="Save Audio File As..."
    )
    if not save_path:
        return

    # Reset progress bar
    progress_var.set(0)
    progress_bar.update()

    # Run TTS in separate thread
    threading.Thread(
        target=run_tts_thread,
        args=(text, save_path, voice, rate_percent, lambda val: root.after(0, progress_var.set, val)),
        daemon=True
    ).start()

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Text to Speech with Indian Voices & Target Duration")
root.geometry("750x600")

# Text input
tk.Label(root, text="👉 Paste or type text below (Hindi or English):", font=("Arial", 12)).grid(row=0, column=0, columnspan=2, pady=5)
text_box = tk.Text(root, wrap=tk.WORD, font=("Arial", 12), height=18, width=80)
text_box.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

# Voice selection
tk.Label(root, text="🎙 Select Voice:", font=("Arial", 11)).grid(row=2, column=0, sticky="e", padx=5, pady=5)
voice_var = tk.StringVar(value="Hindi Female (Swara)")
voice_dropdown = ttk.Combobox(root, textvariable=voice_var, values=list(VOICES.keys()), state="readonly", font=("Arial", 11))
voice_dropdown.grid(row=2, column=1, sticky="w", padx=5, pady=5)

# Duration input
tk.Label(root, text="⏱ Target Duration (seconds):", font=("Arial", 11)).grid(row=3, column=0, sticky="e", padx=5, pady=5)
duration_var = tk.StringVar(value="60")
tk.Entry(root, textvariable=duration_var, font=("Arial", 11), width=10).grid(row=3, column=1, sticky="w", padx=5, pady=5)

# Convert button
tk.Button(root, text="🎤 Convert to Speech", command=run_tts, font=("Arial", 13, "bold"), bg="lightgreen").grid(row=4, column=0, columnspan=2, pady=10)

# Progress bar
progress_var = tk.IntVar()
progress_bar = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate", variable=progress_var, maximum=100)
progress_bar.grid(row=5, column=0, columnspan=2, pady=15)
progress_label = tk.Label(root, text="Progress: 0%", font=("Arial", 11))
progress_label.grid(row=6, column=0, columnspan=2, pady=5)

def update_label(*args):
    progress_label.config(text=f"Progress: {progress_var.get()}%")

progress_var.trace_add("write", update_label)

# Start GUI
root.mainloop()

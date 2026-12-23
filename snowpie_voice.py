import asyncio
import json
import sqlite3
import tempfile
import os
import time
import subprocess
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import pygame
import edge_tts
import re
from windows_control import open_application
import threading
import html
from bs4 import BeautifulSoup
import json
from vosk import Model, KaldiRecognizer
from urllib.parse import quote
from faster_whisper import WhisperModel
from urllib.request import Request, urlopen

# Configuration
MODEL = "xeno"
OLLAMA_URL = "http://localhost:11434/api/chat"
DB_PATH = r"C:\Snowpie\memory\snowpie_memory.db"

SAMPLE_RATE = 16000
RECORD_SECONDS = 8

def load_chat_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)

    conn.commit()

    cursor.execute("""
        SELECT role, content
        FROM chat_history
        ORDER BY id DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    conn.close()

    return [
        {"role": role, "content": content}
        for role, content in reversed(rows)
    ]


def save_chat_message(role, content):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chat_history (role, content)
        VALUES (?, ?)
    """, (role, content))

    cursor.execute("""
        DELETE FROM chat_history
        WHERE id NOT IN (
            SELECT id FROM chat_history
            ORDER BY id DESC
            LIMIT 10
        )
    """)

    conn.commit()
    conn.close()

# Load local speech recognition model
print("Xeno: Initialising speech recognition...")
whisper = WhisperModel(
    "tiny",
    device="cpu",
    compute_type="int8",
    cpu_threads=6,
    num_workers=1
)

pygame.mixer.init()

history = load_chat_history()

# Load saved memories
def get_memories():
    db = sqlite3.connect(DB_PATH)
    rows = db.execute(
        "SELECT memory FROM memories ORDER BY id"
    ).fetchall()
    db.close()
    return [row[0] for row in rows]

def web_search(query):

    print("Xeno: Searching the internet...")

    search_url = (
        "https://html.duckduckgo.com/html/?q="
        + quote(query)
    )

    request = Request(
        search_url,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    try:
        with urlopen(request, timeout=15) as response:
            html_content = response.read()

        soup = BeautifulSoup(
            html_content,
            "html.parser"
        )

        results = soup.select(".result")

        search_results = []

        for result in results[:5]:

            title_element = result.select_one(
                ".result__title"
            )

            snippet_element = result.select_one(
                ".result__snippet"
            )

            if title_element and snippet_element:

                title = title_element.get_text(
                    " ",
                    strip=True
                )

                snippet = snippet_element.get_text(
                    " ",
                    strip=True
                )

                search_results.append(
                    f"Title: {title}\n"
                    f"Information: {snippet}"
                )

        if not search_results:
            return "No search results found."

        return "\n\n".join(search_results)

    except Exception as error:

        return (
            "Internet search failed: "
            + str(error)
        )

# Record microphone audio

# Record microphone audio with automatic silence detection
def listen():
    print("\nXeno: Listening... Speak now.")

    sample_rate = SAMPLE_RATE
    silence_limit = 1.5
    max_duration = 12
    block_duration = 0.1
    block_size = int(sample_rate * block_duration)

    silence_blocks = 0
    silence_threshold = 0.015
    audio_chunks = []
    speech_started = False
    start_time = time.time()

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="float32",
        blocksize=block_size
    ) as stream:

        while True:
            data, overflowed = stream.read(block_size)
            audio = data.flatten()
            audio_chunks.append(audio)

            volume = np.sqrt(np.mean(audio ** 2))

            if volume > silence_threshold:
                speech_started = True
                silence_blocks = 0
            elif speech_started:
                silence_blocks += 1

            elapsed = time.time() - start_time

            if speech_started and silence_blocks * block_duration >= silence_limit:
                break

            if elapsed >= max_duration:
                break

    if not speech_started:
        print("Xeno: I couldn't hear anything.")
        return np.array([], dtype="float32")

    return np.concatenate(audio_chunks)
def handle_windows_command(text):

    text = text.lower().strip()

    commands = {
        "open notepad": "notepad",
        "open calculator": "calculator",
        "open file explorer": "file explorer"
    }

    for phrase, app in commands.items():
        if phrase in text:
            return open_application(app)

    return None
# Convert speech into text
def transcribe(audio):
    with tempfile.NamedTemporaryFile(
        suffix=".wav", delete=False
    ) as temp:
        audio_path = temp.name

    try:
        wav.write(audio_path, SAMPLE_RATE, audio)

        segments, info = whisper.transcribe(
            audio_path,
            beam_size=1,
            vad_filter=True
        )

        text = " ".join(
            segment.text for segment in segments
        ).strip()

        return text, info.language

    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)


# Ask Xeno using Ollama
# Ask Xeno using Ollama with conversation memory
def ask_snowpie(user_text):

    memories = get_memories()

    memory_text = "\n".join(
        "- " + memory for memory in memories
    )

    system_prompt = """
You are Xeno, a calm, sophisticated,
JARVIS-inspired personal AI assistant.

PERSONALITY:
- Communicate naturally and intelligently.
- Be polite, confident and professional.
- Keep answers clear and useful.

CONVERSATION:
- Remember recent conversations.
- Understand follow-up questions.
- Understand references to previously
  mentioned people, objects and topics.
- Avoid repeating information unnecessarily.

LANGUAGE:
- Understand English and Telugu.
- Reply in the language used by the user.

MEMORY:
- Use saved memories when relevant.
- Never invent memories or capabilities.

Saved user memories:
""" + (
        memory_text if memory_text
        else "No saved memories."
    )

    # Use the latest 10 messages
    recent_history = history[-10:]

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ] + recent_history + [
        {
            "role": "user",
            "content": user_text
        }
    ]

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    print("Xeno: Thinking...")

    start_time = time.time()

    with urlopen(request, timeout=300) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    answer = result["message"]["content"]

    print(
        "Xeno: Response received in",
        round(time.time() - start_time, 2),
        "seconds"
    )

    history.append({
        "role": "user",
        "content": user_text
    })
    save_chat_message("user", user_text)

    history.append({
        "role": "assistant",
        "content": answer
    })
    save_chat_message("assistant",answer)

    # Keep only the latest 10 messages
    if len(history) > 10:
        del history[:-10]

    return answer

def clean_for_speech(text):
    # Remove HTML tags
    text = BeautifulSoup(text, "html.parser").get_text(" ")

    # Remove URLs
    text = re.sub(r"https?://\S+", "", text)

    # Remove Markdown code blocks
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)

    # Remove Markdown formatting
    text = re.sub(r"[*_~`#]", "", text)

    # Remove common emoji and symbol characters
    text = re.sub(
        r"[\U0001F300-\U0001FAFF"
        r"\U00002600-\U000027BF"
        r"\U0000FE0F"
        r"\U0000200D]+",
        "",
        text
    )

    # Clean extra spaces
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def listen_for_stop(stop_event):

    model = Model(r"C:\Snowpie\wake_model")

    recognizer = KaldiRecognizer(
        model,
        SAMPLE_RATE
    )
    recognizer.SetWords(True)
    print("stop detector: Listening...")

    try:
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=4000,
            dtype="int16",
            channels=1
        ) as stream:

            while not stop_event.is_set():

                data, overflowed = stream.read(2000)
             

                if recognizer.AcceptWaveform(bytes(data)):

                    result = json.loads(
                        recognizer.Result()
                    )

                    spoken = result.get("text", "").lower().strip()
                    words = result.get("result", [])
                    confidence = (
                        sum(word["conf"] for word in words) / len(words)
                        if words else 0
                    )
                    if spoken:
                        print("Stop detector heard:", spoken)
                    valid_commands = [
                        "stop xeno",
                        "stop zeno"
                     ]
                    if spoken in valid_commands and confidence >= 0.65:

                          print("XENO: Speech interrupted!")
                          pygame.mixer.music.stop()
                          stop_event.set()
                          return

    except Exception as error:
        if not stop_event.is_set():
            print("Interruption detector error:", error)

# Generate female English or Telugu voice
async def generate_voice(text, language):

    piper_exe = r"C:\Snowpie\.venv\Scripts\piper.exe"

    if language == "te":
        voice_model = r"C:\Snowpie\voices\te_IN-maya-medium.onnx"
    else:
        voice_model = r"C:\Snowpie\voices\en_US-amy-medium.onnx"

    with tempfile.NamedTemporaryFile(
        suffix=".wav", delete=False
    ) as temp:
        audio_path = temp.name

    try:
        speech_text = clean_for_speech(text)

        # Remove invalid Unicode surrogate characters
        speech_text = re.sub(
            r"[\ud800-\udfff]", "", speech_text
        )

        # Convert text into UTF-8 bytes
        speech_bytes = speech_text.encode("utf-8")

        result = subprocess.run(
            [
                piper_exe,
                "-m", voice_model,
                "-f", audio_path
            ],
            input=speech_bytes,
            capture_output=True,
            check=True
        )

        pygame.mixer.music.load(audio_path)

        stop_event = threading.Event()

        stop_listener = threading.Thread(
                target=listen_for_stop,
                args=(stop_event,),
                daemon=True
       )

        stop_listener.start()

        pygame.mixer.music.play()

        try:
              while pygame.mixer.music.get_busy():
                      await asyncio.sleep(0.1)

        finally:
               stop_event.set()
               pygame.mixer.music.stop()
               stop_listener.join(timeout=2)

    except subprocess.CalledProcessError as error:
        print("Xeno voice error:", error.stderr.decode(
            "utf-8", errors="replace"
        ))

    except Exception as error:
        print("Xeno playback error:", error)

    finally:
        pygame.mixer.music.unload()

        if os.path.exists(audio_path):
            os.remove(audio_path)

def wait_for_wake_word():

    print("\nXeno is waiting for 'Hey Xeno'...")

    model = Model(r"C:\Snowpie\wake_model")

    phrases = [
        "hey xeno",
        "hello xeno",
        "hey zeno",
        "hello zeno",
        "xeno",
        "zeno"
    ]

    recognizer = KaldiRecognizer(
        model,
        SAMPLE_RATE,
        json.dumps(phrases)
    )

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=4000,
        dtype="int16",
        channels=1
    ) as stream:

        while True:

            data, overflowed = stream.read(2000)

            if recognizer.AcceptWaveform(bytes(data)):

                result = json.loads(recognizer.Result())
                spoken = result.get("text", "").lower()

                if spoken:
                    print("Heard:", spoken)

                if "zeno" in spoken or "xeno" in spoken:
                    print("\nXENO ACTIVATED!")
                    return

# Main assistant
def main():

    print("\n================================")
    print("          XENO AI")
    print("================================")
    print("Hands-free mode enabled")
    print("Say: Hey Xeno")
    print("--------------------------------")

    while True:

        try:

            # Wait for wake word
            wait_for_wake_word()

            # Respond to activation
            asyncio.run(
                generate_voice("I'm listening.", "en")
            )

            # Listen to user command
            audio = listen()

            if len(audio) == 0:
                continue

            # Convert speech into text
            text, language = transcribe(audio)

            if not text:
                print("Xeno: I couldn't understand that.")
                continue

            print("\nYou said:", text)
            print("Detected language:", language)
                       # Correct common speech recognition errors
            text = text.lower().strip()

            corrections = {
                "note tag": "open notepad",
                "no pad": "open notepad",
                "not pad": "open notepad",
                "calculate": "open calculator",
                "file explorer": "open file explorer"
            }

            if text in corrections:
                text = corrections[text]

            print("Xeno command:", text)

            # Generate AI response
            start = time.perf_counter()

            command_result = handle_windows_command(text)

            if command_result:
                 answer = command_result
            else:
                   answer = ask_snowpie(text)

            print("\nXeno:", answer)

            print(
                "AI thinking time:",
                round(time.perf_counter() - start, 2),
                "seconds"
            )

            # Speak response
            asyncio.run(
                generate_voice(answer, "en")
            )

        except KeyboardInterrupt:
            print("\nXeno shutting down.")
            break

        except Exception as error:
            print("\nXeno encountered an error:")
            print(error)

if __name__ == "__main__":
    main()
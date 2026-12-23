import sqlite3
import json
import urllib.request
import urllib.error

DB_PATH = r"C:\Snowpie\memory\snowpie_memory.db"
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "snowpie"

# Create the local memory database
db = sqlite3.connect(DB_PATH)
db.execute("""
CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
db.commit()

def get_memories():
    rows = db.execute(
        "SELECT id, memory FROM memories ORDER BY id"
    ).fetchall()
    return rows

def remember(text):
    db.execute(
        "INSERT INTO memories (memory) VALUES (?)",
        (text,)
    )
    db.commit()
    print("Snowpie: Memory saved successfully.")

def show_memories():
    memories = get_memories()

    if not memories:
        print("Snowpie: My memory is currently empty.")
        return

    print("\n--- SNOWPIE MEMORY ---")
    for memory_id, memory in memories:
        print(f"{memory_id}. {memory}")
    print("---------------------")

def forget(memory_id):
    cursor = db.execute(
        "DELETE FROM memories WHERE id = ?",
        (memory_id,)
    )
    db.commit()

    if cursor.rowcount:
        print("Snowpie: Memory deleted.")
    else:
        print("Snowpie: Memory ID not found.")

def chat(user_text, history):
    memories = get_memories()

    memory_text = "\n".join(
        f"- {item[1]}" for item in memories
    )

    system_prompt = """
You are Snowpie, a personal AI assistant inspired by JARVIS.

Be intelligent, calm, precise, friendly and professional.
Use clear explanations and occasional subtle humour.
Help with programming, research, learning and productivity.

The following are saved memories about your user.
Use them when relevant, but never invent additional memories.

SAVED MEMORIES:
""" + (memory_text if memory_text else "No saved memories yet.")

    messages = [
        {"role": "system", "content": system_prompt}
    ] + history + [
        {"role": "user", "content": user_text}
    ]

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))

        reply = result["message"]["content"]

        print("\nSnowpie:", reply, "\n")

        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": reply})

    except urllib.error.URLError as error:
        print("Snowpie: Cannot connect to Ollama.")
        print("Check whether Ollama is running.", error)

    except Exception as error:
        print("Snowpie: Something went wrong:", error)


def main():
    print("\n================================")
    print("       SNOWPIE PERSONAL AI")
    print("================================")
    print("Commands:")
    print("/remember <information>")
    print("/memories")
    print("/forget <memory ID>")
    print("/clear")
    print("/quit")
    print("--------------------------------")

    history = []

    while True:
        try:
            user_text = input("\nYou: ").strip()

            if not user_text:
                continue

            if user_text == "/quit":
                print("Snowpie: Until next time.")
                break

            elif user_text.startswith("/remember "):
                remember(user_text[10:])

            elif user_text == "/memories":
                show_memories()

            elif user_text.startswith("/forget "):
                try:
                    forget(int(user_text[8:]))
                except ValueError:
                    print("Snowpie: Enter a valid memory ID.")

            elif user_text == "/clear":
                history.clear()
                print("Snowpie: Conversation context cleared.")

            else:
                chat(user_text, history)

        except KeyboardInterrupt:
            print("\nSnowpie: Session ended.")
            break

    db.close()


if __name__ == "__main__":
    main()
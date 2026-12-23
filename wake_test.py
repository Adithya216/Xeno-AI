
import json
import sounddevice as sd
from vosk import Model, KaldiRecognizer

MODEL_PATH = r"C:\Snowpie\wake_model"
SAMPLE_RATE = 16000

print("Loading Xeno wake detector...")

model = Model(MODEL_PATH)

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

recognizer.SetWords(True)

print("\nXeno is listening...")
print("Say: Hey Xeno")

try:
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
                    print("Recognized:", spoken)

                    if "xeno" in spoken:
                        print("\nXENO ACTIVATED!")
                        break

except KeyboardInterrupt:
    print("\nTest stopped.")
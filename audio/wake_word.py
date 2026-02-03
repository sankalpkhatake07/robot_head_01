import sounddevice as sd
import numpy as np
import speech_recognition as sr

recognizer = sr.Recognizer()

WAKE_WORDS = ["hey neo", "hello neo", "hi neo"]

SAMPLE_RATE = 16000
DURATION = 2  # seconds per listen window


def wait_for_wake_word():
    print("💤 Robot idle... say 'Hey Neo'")

    while True:
        try:
            # Record short audio chunk
            audio = sd.rec(
                int(DURATION * SAMPLE_RATE),
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="int16"
            )
            sd.wait()

            # Ignore silence
            if not audio.any():
                continue

            audio_bytes = audio.tobytes()
            audio_data = sr.AudioData(audio_bytes, SAMPLE_RATE, 2)

            text = recognizer.recognize_google(audio_data).lower()
            print("👂 Heard:", text)

            for word in WAKE_WORDS:
                if word in text:
                    return True

        except Exception:
            # Ignore recognition errors and keep listening
            pass


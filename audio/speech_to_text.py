import sounddevice as sd
import speech_recognition as sr

recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True

SAMPLE_RATE = 16000
DURATION = 4  # seconds


def listen():
    try:
        print("🎤 Listening (sounddevice)...")

        audio_data = sd.rec(
            int(DURATION * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16"
        )
        sd.wait()

        audio = sr.AudioData(audio_data.tobytes(), SAMPLE_RATE, 2)
        text = recognizer.recognize_google(audio).strip()

        if len(text) < 2:
            return None

        print("🧍 You:", text)
        return text

    except sr.UnknownValueError:
        return None
    except Exception as e:
        print("❌ STT error:", e)
        return None


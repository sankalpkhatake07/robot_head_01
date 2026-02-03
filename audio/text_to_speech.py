import subprocess

def speak(text):
    print("🤖 Robot:", text)
    subprocess.Popen(
        ["espeak-ng", "-s", "150", text],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


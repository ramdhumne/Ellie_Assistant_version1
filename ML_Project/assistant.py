import pyttsx3
import speech_recognition as sr
import datetime
import re
import threading
import queue
import webbrowser

try:
    import pythoncom  # Windows only, needed to use SAPI5 from a thread
except ImportError:
    pythoncom = None


recognizer = sr.Recognizer()


def create_engine():
    try:
        eng = pyttsx3.init("sapi5")
        print("Engine initialized with SAPI5")
    except Exception as e:
        print(f"SAPI5 init failed: {e}")
        eng = pyttsx3.init()
        print("Engine initialized with default backend")

    voices = eng.getProperty("voices")
    print(f"Available voices: {len(voices)}")
    if voices:
        idx = 1 if len(voices) > 1 else 0
        eng.setProperty("voice", voices[idx].id)
        print(f"Using voice: {voices[idx].name}")

    eng.setProperty("rate", 150)
    eng.setProperty("volume", 1.0)
    print("Engine configured successfully")
    return eng


# speech engine
speech_queue = queue.Queue()


def speech_worker():
    """Speak queued text until None is received.

    The engine is created here because SAPI5 objects belong to the thread
    that creates them.
    """
    if pythoncom:
        pythoncom.CoInitialize()

    engine = None
    while True:
        text = speech_queue.get()
        try:
            if text is None:
                break
            if engine is None:
                engine = create_engine()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[SPEECH THREAD ERROR] {e}")
            engine = None  # recreate it for the next phrase
        finally:
            # lets speech_queue.join() know this phrase is finished
            speech_queue.task_done()

    engine = None
    if pythoncom:
        pythoncom.CoUninitialize()


def speak(text):
    print(f"[SPEAKING] {text}")
    speech_queue.put(text)


def listen():
    # wait until everything has been spoken, so Ellie doesn't hear itself
    speech_queue.join()

    with sr.Microphone() as source:
        print("Listening...")
        try:
            # allow a bit more time for longer phrases
            audio = recognizer.listen(source, timeout=7, phrase_time_limit=10)
            text = recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text.lower()

        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None


def setup_mic():
    with sr.Microphone() as source:
        print("Calibrating microphone... Stay silent")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        recognizer.pause_threshold = 0.8
        recognizer.energy_threshold = max(recognizer.energy_threshold, 300)
        print("Calibration complete")


def has_word(command, *words):
    """Return True if any of the words appears as a whole word."""
    return any(re.search(rf"\b{re.escape(word)}\b", command) for word in words)


def play_on_youtube(topic, error_message):
    try:
        # imported here because it is optional and needs internet to load
        import pywhatkit
    except Exception as e:
        speak("pywhatkit is not available. Cannot use YouTube.")
        print(f"pywhatkit import error: {e}")
        return

    try:
        pywhatkit.playonyt(topic)
    except Exception as e:
        speak(error_message)
        print(f"pywhatkit error: {e}")


def handle_command(command):
    """Run a command. Returns False when the assistant should stop."""
    if command is None:
        print("No command received")
        return True

    print(f"Processing command: {command}")

    # "search" and "play" come first: the rest of the phrase is free text
    # and may contain words used by other commands ("play hello by adele")
    if command.startswith("search "):
        topic = command[len("search "):].strip()
        speak(f"Searching YouTube for {topic}")
        play_on_youtube(topic, "Failed to search YouTube")

    elif command.startswith("play "):
        song = command[len("play "):].strip()
        speak(f"Playing {song}")
        play_on_youtube(song, "Failed to play the requested song")

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif has_word(command, "time"):
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {current_time}")

    elif has_word(command, "bye", "goodbye"):
        speak("Goodbye!")
        return False

    elif has_word(command, "hello"):
        speak("Hello! How can I help you?")

    else:
        speak("I didn't understand that")

    return True


def main():
    setup_mic()

    speaker = threading.Thread(target=speech_worker, daemon=True)
    speaker.start()

    speak("Hello Master, I'm Ellie your assistant")
    speak("Hello, my name is Ellie.")
    speak("I am a virtual assistant.")
    speak("Assistant activated.")

    running = True
    while running:
        running = handle_command(listen())

    # let the speech thread finish talking before exiting
    speech_queue.put(None)
    speaker.join()


if __name__ == "__main__":
    main()

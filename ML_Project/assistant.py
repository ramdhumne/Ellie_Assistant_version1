import pyttsx3
import speech_recognition as sr
import time
import datetime
import threading
import queue
import webbrowser
import pythoncom

try:
    import pywhatkit
    has_pywhatkit = True
except Exception:
    pywhatkit = None
    has_pywhatkit = False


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


engine = create_engine()

#speech engine 
speech_queue = queue.Queue()

def speech_worker():
    pythoncom.CoInitialize()  

    global engine
    while True:
        text = speech_queue.get()
        if text is None:
            break
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[SPEECH THREAD ERROR] {e}")
            engine = create_engine()

    pythoncom.CoUninitialize()




def speak(text):
    print(f"[SPEAKING] {text}")
    speech_queue.put(text)


# Initial greeting
def listen():
    # ensure any queued speech finishes before listening
    while not speech_queue.empty():
        time.sleep(0.05)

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


def handle_command(command):

    if command is None:
        print("No command received")
        return True

    print(f"Processing command: {command}")

    if "hello" in command:
        speak("Hello! How can I help you?")

    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {current_time}")

    elif "bye" in command:
        speak("Goodbye!")
        return False

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://google.com")


    elif command.startswith("search "):
        topic = command.replace("search", "").strip()
        speak(f"Searching YouTube for {topic}")
        if has_pywhatkit:
            try:
                pywhatkit.playonyt(topic)
            except Exception as e:
                speak("Failed to search YouTube")
                print(f"pywhatkit error: {e}")
        else:
            speak("pywhatkit is not installed. Cannot search YouTube.")


    elif command.startswith("play "):
        song = command.replace("play", "").strip()
        speak(f"Playing {song}")
        if has_pywhatkit:
            try:
                pywhatkit.playonyt(song)
            except Exception as e:
                speak("Failed to play the requested song")
                print(f"pywhatkit error: {e}")
        else:
            speak("pywhatkit is not installed. Cannot play music.")

    else:
        speak("I didn't understand that")

    return True



setup_mic()


try:
    engine.say("Hello Master, I'm Ellie your assistant")
    engine.runAndWait()
    print("Direct TTS test succeeded")
except Exception as e:
    print(f"Direct TTS test failed: {e}")

# start background speaker thread
threading.Thread(target=speech_worker, daemon=True).start()

# initial greetings (use queued speech)
speak("Hello, my name is Ellie.")
speak("I am a virtual assistant.")
speak("Assistant activated.")

running = True
while running:
    command = listen()
    running = handle_command(command)

# Stop the speech thread
speech_queue.put(None)

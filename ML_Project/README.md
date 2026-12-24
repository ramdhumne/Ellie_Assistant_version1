# Ellie Voice Assistant

A simple voice-controlled virtual assistant built with Python that can perform various tasks through voice commands.

## Features

- **Voice Recognition**: Listens to your commands using speech recognition
- **Text-to-Speech**: Responds with synthesized speech
- **Time Telling**: Tells the current time
- **Web Browsing**: Opens YouTube and Google in your default browser
- **YouTube Integration**: Searches for and plays videos on YouTube (requires pywhatkit)
- **Basic Conversation**: Responds to greetings and farewells

## Requirements

- Python 3.6+
- Microphone for voice input
- Internet connection for speech recognition and YouTube features
- Windows (uses SAPI5 for text-to-speech)

## Dependencies

- `pyttsx3` - Text-to-speech engine
- `speech_recognition` - Speech recognition using Google Speech API
- `PyAudio` - Microphone access
- `pywin32` - Windows speech support
- `pywhatkit` - YouTube integration (optional)

## Installation

1. Clone or download this repository
2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   ```
3. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
4. Install the packages, from the repository's root folder:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the assistant, from the repository's root folder:
   ```bash
   python ML_Project/assistant.py
   ```

2. The assistant will greet you and start listening for commands.

3. Available commands:
   - "hello" - Get a greeting response
   - "time" - Hear the current time
   - "open youtube" - Open YouTube in browser
   - "open google" - Open Google in browser
   - "search [topic]" - Search YouTube for a topic
   - "play [song]" - Play a song on YouTube
   - "bye" - Exit the assistant

## Notes

- The assistant uses Google's speech recognition service, so an internet connection is required.
- Make sure your microphone is properly configured and not muted.
- The assistant is designed for Windows and uses the SAPI5 voice engine.
- pywhatkit is optional - if not installed, YouTube search/play features will be disabled.

## Tests

The tests need no microphone or speakers:

```bash
pip install pytest
pytest
```

## Troubleshooting

- If speech recognition fails, check your internet connection and microphone settings.
- If text-to-speech doesn't work, ensure you have the necessary voice packages installed on Windows.
- For YouTube features, make sure pywhatkit is installed and up to date.

import queue
import sys
import threading
import time
import types

import pytest

import assistant


@pytest.fixture
def spoken(monkeypatch):
    phrases = []
    monkeypatch.setattr(assistant, "speak", phrases.append)
    return phrases


@pytest.fixture
def played(monkeypatch):
    topics = []
    fake = types.SimpleNamespace(playonyt=topics.append)
    monkeypatch.setitem(sys.modules, "pywhatkit", fake)
    return topics


@pytest.fixture
def opened(monkeypatch):
    urls = []
    monkeypatch.setattr(assistant.webbrowser, "open", urls.append)
    return urls


@pytest.mark.parametrize("command, topic", [
    ("play hello by adele", "hello by adele"),
    ("play time by pink floyd", "time by pink floyd"),
    ("play bye bye bye", "bye bye bye"),
    ("play playground", "playground"),
    ("search how to search google", "how to search google"),
])
def test_play_and_search_keep_the_whole_topic(command, topic, spoken, played):
    assert assistant.handle_command(command) is True
    assert played == [topic]
    assert len(spoken) == 1


@pytest.mark.parametrize("command, reply", [
    ("hello ellie", "Hello! How can I help you?"),
    ("what time is it", "The time is "),
    ("sometimes", "I didn't understand that"),
])
def test_replies(command, reply, spoken):
    assert assistant.handle_command(command) is True
    assert len(spoken) == 1
    assert spoken[0].startswith(reply)


@pytest.mark.parametrize("command", ["bye", "goodbye ellie"])
def test_bye_stops(command, spoken):
    assert assistant.handle_command(command) is False
    assert spoken == ["Goodbye!"]


@pytest.mark.parametrize("command, url", [
    ("open youtube", "https://youtube.com"),
    ("open google", "https://google.com"),
])
def test_open_sites(command, url, spoken, opened):
    assert assistant.handle_command(command) is True
    assert opened == [url]


def test_nothing_heard_keeps_running(spoken):
    assert assistant.handle_command(None) is True
    assert spoken == []


def test_missing_pywhatkit_is_reported(spoken, monkeypatch):
    monkeypatch.setitem(sys.modules, "pywhatkit", None)
    assert assistant.handle_command("play a song") is True
    assert "not available" in spoken[-1]


class SlowEngine:
    def __init__(self, finished):
        self.finished = finished

    def say(self, text):
        self.text = text

    def runAndWait(self):
        time.sleep(0.1)
        if self.text == "broken":
            raise RuntimeError("speech failed")
        self.finished.append(self.text)


@pytest.fixture
def finished(monkeypatch):
    phrases = []
    monkeypatch.setattr(assistant, "speech_queue", queue.Queue())
    monkeypatch.setattr(assistant, "create_engine", lambda: SlowEngine(phrases))
    return phrases


def test_listen_waits_until_speech_is_finished(finished, monkeypatch):
    heard_after = []

    class FakeMicrophone:
        def __enter__(self):
            heard_after.extend(finished)

        def __exit__(self, *args):
            pass

    fake_recognizer = types.SimpleNamespace(
        listen=lambda *args, **kwargs: "audio",
        recognize_google=lambda audio: "Hello",
    )
    monkeypatch.setattr(assistant.sr, "Microphone", FakeMicrophone)
    monkeypatch.setattr(assistant, "recognizer", fake_recognizer)

    threading.Thread(target=assistant.speech_worker, daemon=True).start()
    for text in ("one", "broken", "two"):
        assistant.speak(text)

    assert assistant.listen() == "hello"
    # a failed phrase must neither block listening nor stop later speech
    assert heard_after == ["one", "two"]
    assistant.speech_queue.put(None)


def test_goodbye_is_spoken_before_exit(finished, monkeypatch):
    monkeypatch.setattr(assistant, "setup_mic", lambda: None)
    monkeypatch.setattr(assistant, "listen", lambda: "bye")
    assistant.main()
    assert finished[-1] == "Goodbye!"

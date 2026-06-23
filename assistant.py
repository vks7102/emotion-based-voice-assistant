import time
import threading
import numpy as np
import pvporcupine

from audio.recorder import record_audio, get_stream
from audio.stt import speech_to_text
from audio.tts import speak, stop_speaking, is_speaking, is_ai_speaking, get_volume_threshold
from ml.emotion_model import detect_emotion
from services.llm import generate_response

from gui import gui_log, set_state

import config


# =========================
# WAKE WORD SETUP
# =========================
porcupine = pvporcupine.create(
    access_key=config.access_key,
    keywords=[config.WAKE_WORD]
)

audio_stream = get_stream(porcupine)

# Events to allow manual Start/Stop from the GUI
force_listen_event = threading.Event()
force_record_event = threading.Event()

# Track if user interrupted AI speaking
user_interrupted = False


def start_listening(immediate_record=True):
    """Called from GUI to force the assistant into listening mode.

    If `immediate_record` is True the assistant will start recording right away
    (useful when the user clicks Start and expects immediate capture).
    """
    force_listen_event.set()
    if immediate_record:
        force_record_event.set()


def stop_listening():
    """Called from GUI to stop manual listening and return to wake-word mode."""
    force_listen_event.clear()
    force_record_event.clear()


def assistant_loop():

    global user_interrupted

    gui_log("Assistant running...")
    set_state("idle")

    wake = True
    last_time = time.time()

    while True:

        # If GUI requested manual listening, switch out of wake mode
        manual = force_listen_event.is_set()
        if manual and wake:
            gui_log("Manual start requested")
            set_state("listening")
            wake = False
            last_time = time.time()

        # If GUI cleared manual mode and we are in conversation, return to wake mode
        if not manual and not wake:
            # allow existing loop to time out naturally, or force back to wake
            # when stop requested, return immediately
            # (this makes Stop button return to wake-word mode)
            gui_log("Manual stop requested; returning to wake mode")
            set_state("idle")
            wake = True

        # =========================
        # READ MICROPHONE
        # =========================
        pcm = audio_stream.read(
            porcupine.frame_length,
            exception_on_overflow=False
        )

        pcm = np.frombuffer(pcm, dtype=np.int16)

        volume = np.abs(pcm).mean()

        # =========================
        # WAKE WORD MODE
        # =========================
        if wake:

            set_state("idle")

            if porcupine.process(pcm) >= 0:

                gui_log("Wake word detected!")

                set_state("listening")

                wake = False
                last_time = time.time()

        # =========================
        # CONVERSATION MODE
        # =========================
        else:

            # User speaking (or immediate record requested)
            # Avoid recording while AI is speaking (prevents self-feedback).
            # If the user interrupted the AI (user_interrupted) allow recording.
            if (not is_speaking() and (volume > 200 or force_record_event.is_set())) or user_interrupted:

                # clear manual immediate-record flag
                if force_record_event.is_set():
                    force_record_event.clear()

                set_state("listening")

                # Skip frames if user just interrupted AI (to avoid buffered TTS audio)
                skip_frames = 5 if user_interrupted else 0

                file = record_audio(
                    audio_stream,
                    porcupine,
                    skip_frames=skip_frames
                )

                # clear the user_interrupted flag after we start recording
                user_interrupted = False

                # =========================
                # SPEECH TO TEXT
                # =========================
                set_state("thinking")

                text = speech_to_text(file)

                if not text.strip():

                    set_state("idle")
                    continue

                gui_log("User: " + text)

                # =========================
                # EMOTION DETECTION
                # =========================
                emotion = detect_emotion(
                    file,
                    text
                )

                gui_log("Emotion: " + emotion)

                # =========================
                # LLM RESPONSE
                # =========================
                response = generate_response(
                    text,
                    emotion
                )

                gui_log("AI: " + response)

                # =========================
                # SPEAK RESPONSE
                # =========================
                set_state("speaking")

                # Run speak() in a thread so we can monitor the mic
                # for interruptions while the AI is talking.
                speak_thread = threading.Thread(
                    target=speak,
                    args=(response, emotion),
                    kwargs={"audio_stream": audio_stream, "porcupine": porcupine},
                    daemon=True
                )
                speak_thread.start()

                # Give playback a moment to begin
                time.sleep(0.15)

                # Poll mic while AI speaks — stop if user speaks loudly
                while is_speaking():
                    pcm_i = audio_stream.read(
                        porcupine.frame_length,
                        exception_on_overflow=False
                    )
                    vol_i = np.abs(np.frombuffer(pcm_i, dtype=np.int16)).mean()

                    if vol_i > get_volume_threshold():
                        gui_log("User interrupted AI")
                        stop_speaking()
                        set_state("listening")
                        user_interrupted = True
                        break

                speak_thread.join(timeout=2)

                if not user_interrupted:
                    set_state("listening")

                last_time = time.time()

            # =========================
            # TIMEOUT
            # =========================
            if time.time() - last_time > 30:

                gui_log("Waiting for wake word...")

                set_state("idle")

                wake = True
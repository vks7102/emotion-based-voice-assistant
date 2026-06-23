import requests
import pyaudio
import wave
import io
import threading
import time

import config


# =========================
# GLOBAL STATE
# =========================
_speaking = False
_ai_speaking = False
_speak_lock = threading.Lock()
stop_flag = False

current_stream = None

# Single shared PyAudio instance — creating multiple instances causes
# "double free" crashes on macOS when they are terminated concurrently.
_pa = pyaudio.PyAudio()

# Audio stream and porcupine references for buffer draining
_audio_stream_ref = None
_porcupine_ref = None


# =========================
# CHECK SPEAKING STATE
# =========================
def is_speaking():
    return _speaking


def is_ai_speaking():
    """Check if AI is currently speaking (TTS playback)"""
    with _speak_lock:
        return _ai_speaking


def get_volume_threshold():
    """Return appropriate volume threshold based on AI speaking state"""
    if is_ai_speaking():
        return config.VOLUME_THRESHOLD_DURING_SPEAKING
    return config.VOLUME_THRESHOLD_BASE


# =========================
# EMOTION MAP
# =========================
def map_emotion(emotion):

    return {
        "Happy": "happy",
        "Sad": "sad",
        "Anger": "angry",
        "Fear": "scared",
        "Neutral": "calm"
    }.get(emotion, "calm")


# =========================
# STOP SPEAKING
# =========================
def stop_speaking():

    global stop_flag
    global _speaking
    global _ai_speaking
    global current_stream

    stop_flag = True
    with _speak_lock:
        _speaking = False
        _ai_speaking = False

    time.sleep(0.1)

    try:
        if current_stream:
            current_stream.stop_stream()
            current_stream.close()
    except Exception as e:
        print("Stop error:", e)


# =========================
# PLAY AUDIO
# =========================
def _play_audio(audio_bytes):

    global _speaking
    global _ai_speaking
    global stop_flag
    global current_stream

    try:

        # Read WAV properly
        wav_file = wave.open(
            io.BytesIO(audio_bytes),
            'rb'
        )

        # Reuse the single shared PyAudio instance to avoid double-free on macOS
        stream = _pa.open(
            format=_pa.get_format_from_width(
                wav_file.getsampwidth()
            ),
            channels=wav_file.getnchannels(),
            rate=wav_file.getframerate(),
            output=True
        )

        current_stream = stream

        # _speaking and _ai_speaking already set in speak() before this thread started

        # Start buffer drain thread
        drain_thread = threading.Thread(
            target=_drain_buffer_loop,
            daemon=True,
            name="audio_buffer_drain_thread"
        )
        drain_thread.start()

        chunk_size = 1024

        data = wav_file.readframes(chunk_size)

        while data and not stop_flag:

            stream.write(data)

            data = wav_file.readframes(chunk_size)

    except Exception as e:

        print("Playback error:", e)

    finally:

        try:
            if current_stream:
                current_stream.stop_stream()
                current_stream.close()
        except:
            pass

        _speaking = False
        with _speak_lock:
            _ai_speaking = False


def _drain_buffer_loop():
    """Background thread that continuously drains audio buffer during playback"""
    from audio.recorder import drain_audio_buffer
    
    while True:
        with _speak_lock:
            if not _ai_speaking or stop_flag:
                break
        
        try:
            if _audio_stream_ref and _porcupine_ref:
                drain_audio_buffer(_audio_stream_ref, _porcupine_ref)
        except Exception:
            pass
        time.sleep(0.05)


# =========================
# SPEAK
# =========================
def speak(text, emotion="Neutral", audio_stream=None, porcupine=None):

    global _audio_stream_ref
    global _porcupine_ref
    global _speaking
    global _ai_speaking
    global stop_flag

    if audio_stream:
        _audio_stream_ref = audio_stream
    if porcupine:
        _porcupine_ref = porcupine

    # Mark as speaking immediately — before the API call — so the caller's
    # while is_speaking() loop never sees a False window and exits early.
    _speaking = True
    with _speak_lock:
        _ai_speaking = True
    stop_flag = False

    url = "https://api.cartesia.ai/tts/bytes"

    headers = {
        "Cartesia-Version": "2025-04-16",
        "X-API-Key": config.CARTESIA_API_KEY,
        "Content-Type": "application/json"
    }

    data = {
        "model_id": "sonic-3",

        "transcript": text,

        "voice": {
            "mode": "id",
            "id": "95d51f79-c397-46f9-b49a-23763d3eaa2d"
        },

        "output_format": {
            "container": "wav",
            "encoding": "pcm_s16le",
            "sample_rate": 44100
        },

        "generation_config": {
            "speed": 1,
            "volume": 2,
            "emotion": map_emotion(emotion)
        }
    }

    try:

        response = requests.post(
            url,
            json=data,
            headers=headers
        )

        audio_bytes = response.content

        threading.Thread(
            target=_play_audio,
            args=(audio_bytes,),
            daemon=True
        ).start()

    except Exception as e:

        print("TTS Error:", e)
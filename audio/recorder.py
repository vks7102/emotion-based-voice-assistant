import pyaudio
import wave
import numpy as np
import time
import config

pa = pyaudio.PyAudio()

def get_stream(porcupine):
    return pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length
    )

def drain_audio_buffer(audio_stream, porcupine):
    """Drain available frames from audio buffer without storing them.
    
    Used to prevent TTS output from being recorded back into the mic buffer.
    Returns the count of frames drained.
    """
    frames_drained = 0
    try:
        for _ in range(10):
            try:
                audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
                frames_drained += 1
            except Exception:
                break
    except Exception:
        pass
    return frames_drained


def pause_stream(audio_stream):
    """Pause the audio input stream during TTS playback."""
    try:
        audio_stream.stop_stream()
    except Exception as e:
        print("Error pausing stream:", e)

def resume_stream(audio_stream):
    """Resume the audio input stream after TTS playback."""
    try:
        audio_stream.start_stream()
    except Exception as e:
        print("Error resuming stream:", e)

def record_audio(audio_stream, porcupine, filename="user.wav", skip_frames=0):
    frames = []
    silence_start = None
    start_time = time.time()

    # Skip initial frames if requested (to avoid buffered TTS audio)
    for _ in range(skip_frames):
        try:
            audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
        except Exception:
            pass

    while True:
        data = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
        frames.append(data)

        audio_data = np.frombuffer(data, dtype=np.int16)
        volume = np.abs(audio_data).mean()

        if volume < config.SILENCE_THRESHOLD:
            if silence_start is None:
                silence_start = time.time()
            elif time.time() - silence_start > config.SILENCE_SECONDS:
                break
        else:
            silence_start = None

        if time.time() - start_time > config.MAX_SECONDS:
            break

    wf = wave.open(filename, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(pa.get_sample_size(pyaudio.paInt16))
    wf.setframerate(porcupine.sample_rate)
    wf.writeframes(b''.join(frames))
    wf.close()

    return filename
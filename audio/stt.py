import speech_recognition as sr

recognizer = sr.Recognizer()

def speech_to_text(file):
    try:
        with sr.AudioFile(file) as source:
            audio_data = recognizer.record(source)

        return recognizer.recognize_google(audio_data, language="hi-IN")

    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print("STT error:", e)
        return ""
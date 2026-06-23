import librosa
import numpy as np
from tensorflow.keras.models import load_model
import config

emotion_model = load_model("models/IESC_multi_speaker_model.h5")

def extract_mfcc(file_path):
    y, sr = librosa.load(file_path, sr=None)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40)

    if mfcc.shape[1] < 50:
        mfcc = np.pad(mfcc, ((0,0),(0,50-mfcc.shape[1])))
    else:
        mfcc = mfcc[:, :50]

    return mfcc

def detect_emotion(file, text=""):
    emotions = config.EMOTIONS

    mfcc = extract_mfcc(file)
    mfcc = mfcc.reshape(1, 40, 50, 1)

    prediction = emotion_model.predict(mfcc)[0]
    emotion = emotions[np.argmax(prediction)]

    t = text.lower()
    if "sad" in t:
        emotion = "Sad"
    elif "happy" in t:
        emotion = "Happy"
    elif "angry" in t:
        emotion = "Anger"

    return emotion
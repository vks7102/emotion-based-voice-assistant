# 🎙️ Emotion-Based Voice Assistant

An AI-powered Voice Assistant that listens to user speech, detects emotions from voice input, generates intelligent responses using an LLM, and replies with emotion-aware speech synthesis.

## 🚀 Features

- 🎤 Wake Word Detection using Porcupine
- 🗣️ Speech-to-Text Conversion
- 😊 Emotion Detection from Voice
- 🤖 AI Response Generation using LLM API
- 🔊 Emotion-Aware Text-to-Speech
- 🖥️ Interactive GUI with Live Status Animation
- ⏯️ Start / Stop Listening Controls
- 🚨 User Interruption Detection During AI Speech
- 🌐 Hindi Speech Recognition Support

---

## 📂 Project Structure

```text
emotion-based-voice-assistant/
│
├── main.py
├── assistant.py
├── config.py
├── gui.py
├── requirements.txt
│
├── audio/
│   ├── recorder.py
│   ├── stt.py
│   └── tts.py
│
├── ml/
│   ├── emotion_model.py
│   └── feature_extraction.py
│
├── services/
│   └── llm.py
│
└── models/
    └── IESC_multi_speaker_model.h5
```

---

## 🛠️ Technologies Used

### Frontend
- Tkinter GUI

### Backend
- Python

### AI / Machine Learning
- TensorFlow
- Librosa
- NumPy

### Speech Processing
- SpeechRecognition
- Google Speech API
- Porcupine Wake Word Engine

### Text-to-Speech
- Cartesia AI TTS API

### LLM Integration
- Custom LLM Backend API

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/vks7102/emotion-based-voice-assistant.git

cd emotion-based-voice-assistant
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate Environment:

#### Windows

```bash
venv\Scripts\activate
```

#### Mac/Linux

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Configuration

Open `config.py` and update:

```python
CARTESIA_API_KEY = "YOUR_CARTESIA_API_KEY"
access_key = "YOUR_PORCUPINE_ACCESS_KEY"
```

Configure Wake Word:

```python
WAKE_WORD = "hey google"
```

---

## ▶️ Running the Application

```bash
python main.py
```

The GUI window will open and the assistant will start listening for the configured wake word.

---

## 🔄 Workflow

```text
User Speech
      │
      ▼
Wake Word Detection
      │
      ▼
Audio Recording
      │
      ▼
Speech To Text
      │
      ▼
Emotion Detection
      │
      ▼
LLM Response Generation
      │
      ▼
Emotion-Based Text To Speech
      │
      ▼
Audio Response
```

---

## 😊 Supported Emotions

The system currently supports:

- Happy
- Sad
- Anger
- Fear
- Neutral

These emotions are used to modify the AI voice response style.

---

## 🎨 GUI States

The interface visually represents different assistant states:

| State | Description |
|---------|-------------|
| Idle | Waiting for wake word |
| Listening | Capturing user speech |
| Thinking | Processing input |
| Speaking | AI response playback |

---

## 📦 Dependencies

```text
whisper
pvporcupine
pyaudio
numpy
librosa
tensorflow
speechrecognition
requests
tk
openai
elevenlabs
```

---

## 🔮 Future Improvements

- Multi-language Support
- Chat History Storage
- Face Emotion Detection
- Offline Speech Recognition
- Custom Wake Words
- Voice Cloning
- Mobile Application Support

---

## 👨‍💻 Author

**Vishal Kumar**

GitHub: https://github.com/vks7102

---

## 📜 License

This project is developed for educational and research purposes.

Feel free to modify and enhance the project for learning and personal use.

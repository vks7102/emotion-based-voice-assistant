import requests

def generate_response(user_text, emotion):
    url = "https://mini-project-backed.onrender.com/generate"

    try:
        res = requests.post(url, json={
            "text": user_text,
            "emotion": emotion
        })

        if res.status_code == 200:
            return res.json().get("response", "No response")
        return "API Error"

    except Exception as e:
        print("Error:", e)
        return "Sorry, error occurred"
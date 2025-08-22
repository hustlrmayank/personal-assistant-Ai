import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import requests
import time
import google.generativeai as genai
import os
newsapi = "NEWS_API_KEY"
#configure gemini
genai.configure(api_key="GEMINI_API_KEY")
model = genai.GenerativeModel('gemini-1.5-flash')

# Helper Functions
def speech_to_text() -> str:
    """Converts speech to text using microphone input."""
    try:
        r = sr.Recognizer()
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1)
            print("🎤 Speak Now...")
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        return r.recognize_google(audio)
    except Exception as e:
        return f"Speech Recognition Failed!\n {e}"

def speak_output(text: str) -> str:
    """Reads out the assistant's response using text-to-speech."""
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)  # Speed of speech
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)  # Female voice
        engine.say(text)
        engine.runAndWait()
        return "🗣️ Spoken successfully"
    except Exception as e:
        return f"❌ TTS failed: {e}"

def aiprocess(command: str) -> str:
    """Process command through Gemini AI."""
    try:
        if not command:
            return "Sorry, I didn't receive any input."
        
        response = model.generate_content(command)
        return response.text
    except Exception as e:
        print(f"AI Processing Error: {e}")
        return "Sorry, I encountered an error processing your request."

# Process Command
def processCommand(c):
    if "open google" in c.lower():
        speak_output("Opening Google")
        webbrowser.open("https://google.com")
    elif "open facebook" in c.lower():
        speak_output("Opening Facebook")
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c.lower():
        speak_output("Opening YouTube")
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c.lower():
        speak_output("Opening LinkedIn")
        webbrowser.open("https://linkedin.com")
    elif c.lower().startswith("play"):
        song = c.lower().split(" ")[1]
        if song in musiclibrary.music:
            link = musiclibrary.music[song]
            speak_output(f"Playing {song}")
            webbrowser.open(link)
        else:
            speak_output("Sorry, I couldn't find that song.")
    elif "updates" in c.lower():
        try:
            url = f"https://newsapi.org/v2/everything?q=india&sortBy=publishedAt&apiKey={newsapi}"
            r = requests.get(url)
            data = r.json()
    
            if data.get("status") == "ok":
                articles = data.get("articles", [])
                if not articles:
                    speak_output("Sorry, I couldn't find any news updates.")
                else:
                    speak_output("Here are the latest headlines.")
                    for article in articles[:5]:  # Limit to 5
                        speak_output(article['title'])
            else:
                error_msg = data.get("message", "Unknown error.")
                speak_output(f"News API error: {error_msg}")
                print(f"News API error: {data}")
        except Exception as e:
            speak_output("Failed to fetch news updates.")
            print(f"Error fetching news: {e}")
    else:
       output = aiprocess(command)
       speak_output(output) 


# Main Loop
if __name__ == "__main__":
    speak_output("Initializing Jarvis...")

    while True:
        try:
            print("Listening for wake word...")
            command = speech_to_text()

            if "jarvis" in command.lower():
                speak_output("Hi, how can I help you?")
                print("Wake word detected. Listening for command...")
                command = speech_to_text()
                processCommand(command)

        except Exception as e:
            print(f"Error: {e}")

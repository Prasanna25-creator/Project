import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import datetime

# Initialize the text-to-speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 175)  # speaking speed
engine.setProperty("volume", 1.0)  # max volume

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.listen(source)
    try:
        command = r.recognize_google(audio)
        print(f"🗣️ You said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that. Please say it again.")
        return ""
    except sr.RequestError:
        speak("Sorry, the speech service is not available.")
        return ""

def greet_user():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good morning!")
    elif hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")
    speak("I’m your personal assistant. How can I help you today?")

def open_application(app_name):
    paths = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    }
    if app_name in paths:
        os.startfile(paths[app_name])
        speak(f"Opening {app_name}")
    else:
        speak("Sorry, I don't know that application.")

def respond(command):
    if "hello" in command or "hi" in command:
        speak("Hello there! How are you?")
    
    elif "time" in command:
        time_now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {time_now}")
    
    elif "date" in command:
        today = datetime.date.today().strftime("%B %d, %Y")
        speak(f"Today's date is {today}")

    elif "open google" in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")
    
    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")
    
    elif "search for" in command:
        query = command.split("search for")[-1].strip()
        speak(f"Searching for {query} on Google")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    
    elif "open chrome" in command:
        open_application("chrome")

    elif "open notepad" in command:
        open_application("notepad")
    
    elif "open calculator" in command:
        open_application("calculator")
    
    elif "who are you" in command or "what is your name" in command:
        speak("I’m your personal voice assistant, created just for you!")

    elif "shutdown" in command or "quit" in command or "exit" in command:
        speak("Goodbye! Have a great day!")
        exit()
    
    else:
        speak("Sorry, I don't understand that yet.")

# ------------------ MAIN PROGRAM ------------------
if __name__ == "__main__":
    speak("Voice Assistant activated.")
    greet_user()
    while True:
        command = listen()
        if command:
            respond(command)

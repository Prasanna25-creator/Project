import speech_recognition as sr
import pyttsx3
from gtts import gTTS
from playsound import playsound
from transformers import pipeline
import os
import random
import time

# Initialize engines
recognizer = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

# Load sentiment model
sentiment_analyzer = pipeline("sentiment-analysis")

def speak(text):
    print(f"AI: {text}")
    try:
        engine.say(text)
        engine.runAndWait()
    except:
        tts = gTTS(text)
        tts.save("temp.mp3")
        playsound("temp.mp3")
        os.remove("temp.mp3")

def listen():
    with sr.Microphone() as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio)
            print("You:", text)
            return text.lower()
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that.")
            return ""
        except sr.RequestError:
            speak("Speech service is unavailable.")
            return ""

def get_emotion(user_text):
    result = sentiment_analyzer(user_text)[0]
    return result['label'], result['score']

def reply(user_input):
    emotion, confidence = get_emotion(user_input)
    
    if emotion == "POSITIVE":
        responses = [
            "That's wonderful! Keep that positive energy up!",
            "I'm so happy to hear that you're feeling good!",
            "Yay! Let's make today even better!"
        ]
    elif emotion == "NEGATIVE":
        responses = [
            "I'm sorry to hear that. Want to talk about it?",
            "It’s okay to feel sad sometimes. I'm here for you.",
            "Let’s do something fun to cheer you up!"
        ]
    else:
        responses = ["Hmm, tell me more about that."]
    
    return random.choice(responses)

def main():
    speak("Hi! I'm KidCare AI, your personal assistant and friend.")
    speak("How are you feeling today?")
    
    while True:
        user_input = listen()
        if user_input == "":
            continue
        if "bye" in user_input or "exit" in user_input:
            speak("Goodbye! Remember, you are amazing. See you soon!")
            break
        
        response = reply(user_input)
        speak(response)

if __name__ == "__main__":
    main()

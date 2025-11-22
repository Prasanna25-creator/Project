import pyttsx3
import speech_recognition as sr
import wikipedia

def speak(string):
    engine=pyttsx3.init()
    engine.say(string)
    engine.runAndWait()
def query():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = r.listen(source)

    try:
        text = r.recognize_google(audio)
        print("You said:", text)
        return(text)
    except sr.UnknownValueError:
        print("Sorry, I couldn’t understand what you said.")
        return("")
    except sr.RequestError:
        print("Network error. Please check your internet connection.")
        return("")
def search(string):
    return(wikipedia.summary(string,sentences=1))
speak("Welcome and I am happy to help you")
print("Ask anything")
result=query().lower()
wiki_result=search(result)
print(wiki_result)
speak(wiki_result)
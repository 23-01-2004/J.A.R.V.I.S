import webbrowser
import pyttsx3
import speech_recognition as sr
import platform
import datetime
import time 
import pyautogui
import os
import sys
import json
import torch
import torch.nn as nn
import pickle
import random
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import LabelEncoder

# ----------------------------
# 1. Define model class
# ----------------------------
class IntentModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(IntentModel, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.fc2 = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.dropout(x)
        x = self.fc2(x)
        return x

# ----------------------------
# 2. Load data & model
# ----------------------------
with open("intents.json", "r") as f:
    data = json.load(f)

# Load pickled objects
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
label_encoder = pickle.load(open("label_encoder.pkl", "rb"))

# Model parameters
input_dim = len(vectorizer.get_feature_names_out())
hidden_dim = 64
output_dim = len(label_encoder.classes_)

# Initialize & load model
model = IntentModel(input_dim, hidden_dim, output_dim)
model.load_state_dict(torch.load("intent_model.pth"))
model.eval()

def initialize_engine():
    system = platform.system()
    if system == "Windows":
        engine = pyttsx3.init("sapi5")
    elif system == "Darwin":  # macOS
        engine = pyttsx3.init("nsss")
    else:  # Linux
        engine = pyttsx3.init("espeak")

    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[106].id)
    rate = engine.getProperty('rate')
    engine.setProperty('rate', rate - 30)
    volume = engine.getProperty('volume')
    engine.setProperty('volume', min(volume + 0.15, 1.0))  # cap at 1.0
    return engine

def speak(text):
    engine = initialize_engine()
    engine.say(text)
    engine.runAndWait()

def command():
    r = sr.Recognizer()
    with sr.Microphone() as source :
        print("Listening....", end = "", flush = True)
        r.adjust_for_ambient_noise(source, duration=0.5)
        r.pause_threshold = 1.0
        r.phrase_threshold = 0.3
        r.dynamic_energy_threshold = True
        r.operation_timeout = 5
        r.non_speaking_duration = 0.5
        r.energy_threshold = 4000
        r.phrase_time_limit = 10
        audio = r.listen(source)
    try : 
        print("Recognizing...", end = "", flush = True)
        query = r.recognize_google(audio, language = 'en-in')
        print(f"User said : {query}\n")
    except Exception as e : 
        print("Say that again please")
        return "None"
    return query

def cal_day():
    day = datetime.datetime.today().weekday() + 1
    day_dict = {
        1:"Monday",
        2:"Tuesday",
        3:"Wednesday",
        4:"Thursday",
        5:"Friday",
        6:"Saturday",
        7:"Sunday"
    }
    if day in day_dict.keys():
        day_of_week = day_dict[day]
        print(day_of_week)
    return day_of_week

def wishMe():
    hour = int(datetime.datetime.now().hour)
    t = time.strftime("%I:%M:%p")
    day = cal_day()

    if (hour >=0) and (hour<=12) and ('AM'in t):
        speak(f"Good Morning Boss, today is {day} and the current time is {t}")
    elif (hour>12)and (hour<=16) and ('PM' in t):
        speak(f"Good afternoon boss, today is {day} and the current time is {t}")
    else : 
        speak(f"Good Evening Boss, today is {day} and the current time is {t}")

def social_media(command):
    if 'facebook' in command :
        speak("Opening your facebook")
        webbrowser.open("https://www.facebook.com")
    
    elif 'instagram' in command : 
        speak("Opening your instagram")
        webbrowser.open("https://www.instagram.com/")

    elif 'whatsapp' in command : 
        speak("Opening your whatsapp")
        webbrowser.open("https://www.whatsapp.com")

    elif 'discord' in command : 
        speak("Opening your Discord")
        webbrowser.open("https://www.discord.com")
    elif 'gmail' in command : 
        speak ("Opening your Gmail")
        webbrowser.open("https://www.gmail.com")
    elif 'groww'or'investment' in command : 
        speak('Opening your broking account')
        webbrowser.open("https://www.groww.in")

    else : 
        speak("No proper command found.")

def schedule():
    day = cal_day().lower()
    speak("Boss today's schedule is ")
    week = {
      "monday": "From 9:30 a.m. to 10:30 a.m. you have Algorithm class, then from 11 a.m. you have DSA, and after lunch, you will attend Computer Vision from 2 p.m. onwards.",
      "tuesday": "At 10 a.m. you have Operating Systems, followed by a Database Management class at 11:30 a.m. After lunch, from 2:30 p.m. you will have a Machine Learning lab.",
      "wednesday": "From 9:30 a.m. to 10 a.m. you have Mathematics, then a Software Engineering lecture at 11:00 a.m. After lunch, from 2:00 p.m., you will attend a Deep Learning session.",
      "thursday": "Your day starts at 9:30 a.m. with Data Science, then at 11:45 a.m. you have Computer Networks. After lunch, from 3:00 p.m., you will attend an NLP workshop.",
      "friday": "At 10:30 a.m. you have Compiler Design, followed by Artificial Intelligence at 11:30 a.m. After lunch, from 2:30 p.m., you will work on your Cloud Computing lab.",
      "saturday": "From 9:30 a.m. you have Probability and Statistics, then at 10:30 a.m. you will attend Cybersecurity. After lunch, from 1:30 p.m., you will have a Project Work session.",
      "sunday": "It’s mostly free, but at 11:10 a.m. you have a group study for your Research Paper, and in the evening from 4:00 p.m. you will revise Machine Learning concepts."
}
    if day in week.keys():
        speak(week[day])



def volume_up():
    os.system("osascript -e 'set volume output volume ((output volume of (get volume settings)) + 10)'")

def volume_down():
    os.system("osascript -e 'set volume output volume ((output volume of (get volume settings)) - 10)'")

def mute_volume():
    os.system("osascript -e 'set volume with output muted'")

def openApp(command):
    if "open calculator" in command:
        speak("Opening Calculator for you")
        os.system("open -a Calculator")
    elif "open notepad" in command:
        speak("Opening TextEdit for you")  # macOS equivalent of Notepad
        os.system("open -a TextEdit")
    elif "open finder" in command:
        speak("Opening Finder for you")
        os.system("open -a Finder")
        
def closeApp(command):
    if "close calculator" in command:
        speak ("Closing the calculator")
        os.system("osascript -e 'quit app \"Calculator\"'")
    elif "close notepad" in command : 
        speak("Closing the TextEdit")
        os.system("osascript -e 'quit app \"TextEdit\"'")
    elif "close finder" in command : 
        speak ("Closing the Finder app")
        os.system("osascript -e 'quit app \"Finder\"'")
     


if __name__ == "__main__":
    # wishMe()
    while True:
    #     query = command().lower()
          query = input("Enter your command -> ")
          if ('facebook' in query) or ('whatsapp' in query) or ('discord' in query) or ('instagram' in query) or ('gmail' in query)or ('groww' in query):
              social_media(query)
          elif ("university time table" in query) or ("schedule" in query):
              schedule()
          elif ("Volume up" in query) or ("Increase volume" in query):
              volume_up()
              speak("Volume has been Increased")
          elif ("Volume down" in query) or ("Decrease volume" in query):
              volume_down()
              speak("Volume has been Decreased")
          elif ("Mute" in query) or ("Mute volume" in query):
              mute_volume()
              speak("Volume has been Muted")
          elif ("open calculator"in query) or ("open notepad" in query) or ("open finder" in query):
              openApp(query)
          elif ("close calculator" in query) or ("close notepad" in query) or ("close finder" in query):
              closeApp(query)
          elif ("what" in query)or("who" in query)or("how" in query)or("thanks" in query)or("Hi" in query)or("bye"in query)or("joke" in query)or ("Hello" in query):
              # user_input = input("You: ")
              # if user_input.lower() == "quit":
              #     print("Bot: Goodbye 👋")
              #     break
              X = vectorizer.transform([query]).toarray()
              X = torch.tensor(X, dtype=torch.float32)

              # Prediction
              with torch.no_grad():
                  outputs = model(X)
                  _, predicted = torch.max(outputs, dim=1)
                  tag = label_encoder.inverse_transform(predicted.numpy())[0]

              # Get response
              for intent in data["intents"]:
                  if intent["tag"] == tag:
                      response = random.choice(intent["responses"])
                      speak(f"{response}")
                      print(f"Bot:{response}")
                      break
              
          elif "exit" :
              speak("Ok boss, shutting down systems")
              sys.exit()

          
    #     print(query)



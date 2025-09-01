import pyttsx3
import speech_recognition as sr
import platform
import datetime
import time

def initialize_engine():
    system = platform.system()
    if system == "Windows":
        engine = pyttsx3.init("sapi5")
    elif system == "Darwin":  # macOS
        engine = pyttsx3.init("nsss")
    else:  # Linux
        engine = pyttsx3.init("espeak")

    voices = engine.getProperty('voices')
    
    # For macOS, try to find a clear voice (usually Samantha, Alex, or Victoria)
    if system == "Darwin":
        # Look for preferred voices by name
        preferred_voices = ['com.apple.speech.synthesis.voice.samantha', 
                           'com.apple.speech.synthesis.voice.alex',
                           'com.apple.speech.synthesis.voice.victoria']
        
        voice_found = False
        for preferred in preferred_voices:
            for voice in voices:
                if preferred in voice.id.lower():
                    engine.setProperty('voice', voice.id)
                    voice_found = True
                    print(f"Using voice: {voice.name}")
                    break
            if voice_found:
                break
        
        # If no preferred voice found, use a female voice (typically clearer)
        if not voice_found:
            for voice in voices:
                if voice.gender and 'female' in voice.gender.lower():
                    engine.setProperty('voice', voice.id)
                    print(f"Using voice: {voice.name}")
                    break
            else:
                # Fallback to first available voice
                if voices and len(voices) > 0:
                    engine.setProperty('voice', voices[0].id)
                    print(f"Using voice: {voices[0].name}")
    else:
        # For non-macOS systems, use the original logic but safer indexing
        if voices and len(voices) > 5:
            engine.setProperty('voice', voices[5].id)
        elif voices and len(voices) > 0:
            engine.setProperty('voice', voices[0].id)

    # Optimize speech settings for clarity
    rate = engine.getProperty('rate')
    engine.setProperty('rate', max(rate - 30, 150))  # Slower but not too slow, min 150 WPM
    
    volume = engine.getProperty('volume')
    engine.setProperty('volume', min(volume + 0.15, 0.95))  # Slightly lower max volume to prevent distortion
    
    return engine

def speak(text):
    engine = initialize_engine()
    print(f"Speaking: {text}")
    engine.say(text)
    engine.runAndWait()
    engine.stop()  # Clean up resources

def command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening....", end="", flush=True)
        r.adjust_for_ambient_noise(source, duration=1.0)  # Increased for better noise handling
        r.pause_threshold = 1.2
        r.phrase_threshold = 0.3
        r.dynamic_energy_threshold = True
        r.operation_timeout = 5
        r.non_speaking_duration = 0.8
        r.energy_threshold = 300  # Lower threshold for macOS microphones
        r.phrase_time_limit = 10
        
        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            print("Timeout - no speech detected")
            return "None"
    
    try:
        print("Recognizing...", end="", flush=True)
        query = r.recognize_google(audio, language='en-US')  # Changed to en-US for better recognition
        print(f"User said: {query}\n")
        return query
    except sr.UnknownValueError:
        print("Could not understand audio")
        return "None"
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return "None"
    except Exception as e:
        print(f"Error: {e}")
        print("Say that again please")
        return "None"

def cal_day():
    day = datetime.datetime.today().weekday() + 1
    day_dict = {
        1: "Monday",
        2: "Tuesday", 
        3: "Wednesday",
        4: "Thursday",
        5: "Friday",
        6: "Saturday",
        7: "Sunday"
    }
    day_of_week = day_dict.get(day, "Unknown")
    print(f"Today is: {day_of_week}")
    return day_of_week

def wishMe():
    hour = int(datetime.datetime.now().hour)
    t = time.strftime("%I:%M %p")
    day = cal_day()
    
    if 0 <= hour < 12:
        greeting = "Good Morning"
    elif 12 <= hour < 17:
        greeting = "Good Afternoon"
    else:
        greeting = "Good Evening"
    
    message = f"{greeting} Boss, today is {day} and the current time is {t}"
    speak(message)

if __name__ == "__main__":
    print("Voice Assistant Starting...")
    
    # List available voices for debugging
    engine = pyttsx3.init("nsss")
    voices = engine.getProperty('voices')
    print("Available voices:")
    for i, voice in enumerate(voices):
        print(f"{i}: {voice.name} ({voice.id})")
    engine.stop()
    
    # Start the assistant
    wishMe()
    
    # Uncomment to enable continuous listening
    # print("Say 'exit' to stop the assistant")
    # while True:
    #     query = command().lower()
    #     if query and 'exit' in query:
    #         speak("Goodbye Boss!")
    #         break
    #     elif query != "none":
    #         print(f"You said: {query}")
    #         # Add your command processing logic here

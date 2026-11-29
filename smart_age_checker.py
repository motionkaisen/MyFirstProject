from datetime import date
import pyttsx3


def speak(text):
    """Print the text and say it out loud."""
    print(text)
    engine = pyttsx3.init()
    engine.setProperty('rate', 120)
    engine.setProperty('volume', 1.0)
    engine.say(text)
    engine.runAndWait()
    engine.stop()


try:
    age = int(input("Enter your age: "))
except ValueError:
    speak("Please enter a valid whole number, like 15.")
else:
    if age < 0:
        speak("You are not born yet!")
    elif age > 120:
        speak("Whoa! That age seems unrealistic.")
    else:
        if age <= 3:
            stage = "Baby / Toddler"
        elif age <= 12:
            stage = "Kid"
        elif age <= 17:
            stage = "Teenager"
        elif age <= 59:
            stage = "Adult"
        else:
            stage = "Senior Citizen"

        facts = {
            "Baby / Toddler": "Learning to walk and talk!",
            "Kid": "Great time to stay curious and explore!",
            "Teenager": "Prime time to build strong coding and maths skills!",
            "Adult": "Time to build big projects and a career!",
            "Senior Citizen": "Full of experience and wisdom!",
        }

        birth_year = date.today().year - age
        days_lived = age * 365

        print("\n--- AGE REPORT ---")
        speak(f"Your life stage is {stage}.")
        speak(facts[stage])
        speak(f"You were born around {birth_year}.")
        speak(f"You have lived about {days_lived:,} days.")

        if age < 18:
            speak(f"You become an adult in {18 - age} years.")
        else:
            speak("You are a legal adult.")
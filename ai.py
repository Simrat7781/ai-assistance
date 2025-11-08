from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import os
import playsound
import speech_recognition as sr
from gtts import gTTS
import datetime

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

def speak(text):
    tts = gTTS(text=text, lang="en")
    filename = "voice.mp3"
    tts.save(filename)
    playsound.playsound(filename)

def get_audio():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = r.listen(source)
        said = ""
        try:
            said = r.recognize_google(audio)
            print("You said:", said)
        except Exception as e:
            print("Exception:", str(e))
    return said

def get_calendar_events():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        service = build("calendar", "v3", credentials=creds)
        now = datetime.datetime.utcnow().isoformat() + "Z"
        events_result = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now,
                maxResults=5,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = events_result.get("items", [])
        if not events:
            speak("You have no upcoming events.")
            return
        speak("Here are your next events.")
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            print(start, event["summary"])
            speak(event["summary"])
    except HttpError as error:
        print(f"An error occurred: {error}")

if __name__ == "__main__":
    while True:
        text = get_audio().lower()

        if "hello" in text:
            speak("Hey Harsh")

        elif "what are you doing" in text:
            speak("Nothing, just chillin")

        elif "calendar" in text or "events" in text:
            get_calendar_events()

        elif "stop" in text or "exit" in text:
            speak("Goodbye!")
            break

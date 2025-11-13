import os
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage

# Load Gemini API key
load_dotenv()
google_api_key = os.getenv("GOOGLE_API_KEY")

# Initialize Gemini LLM
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")

# Initialize Speech Recognition + TTS
recognizer = sr.Recognizer()
tts_engine = pyttsx3.init()

# Conversation Memory
conversation_history = []

def speak(text):
    """AI speaks while preventing microphone leakage"""
    global mic_enabled
    mic_enabled = False   # 🔇 pause listening
    tts_engine.say(text)
    tts_engine.runAndWait()
    mic_enabled = True    # 🎙️ resume listening

def listen():
    """Listen from microphone only if enabled"""
    if not mic_enabled:
        return None

    with sr.Microphone() as source:
        print("🎙️ Listening... (say something or type instead)")
        recognizer.adjust_for_ambient_noise(source)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            text = recognizer.recognize_google(audio)
            return text
        except sr.UnknownValueError:
            return None
        except sr.WaitTimeoutError:
            return None

def ai_reply(user_input):
    """Send message to Gemini and get reply"""
    conversation_history.append({"role": "user", "content": user_input})
    prompt = "\n".join([f"{m['role']}: {m['content']}" for m in conversation_history])
    response = llm.invoke([HumanMessage(content=prompt)]).content
    conversation_history.append({"role": "assistant", "content": response})
    return response

# ------------------------------
# Hybrid Conversation Loop
# ------------------------------
mic_enabled = True
print("🤖 AI Assistant Ready! You can TALK or TYPE. (say/enter 'quit' to exit)\n")

while True:
    # 1. Listen from mic
    user_input = listen()

    # 2. If nothing from mic, fall back to text input
    if not user_input:
        try:
            user_input = input("You (type): ")
        except KeyboardInterrupt:
            break

    if not user_input:
        continue

    print("You:", user_input)

    if user_input.lower() in ["quit", "exit", "stop"]:
        break

    # 3. AI generates response
    response = ai_reply(user_input)

    # 4. Show + Speak reply
    print("AI:", response)
    speak(response)

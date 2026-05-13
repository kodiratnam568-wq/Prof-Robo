import speech_recognition as sr
import os 
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
from gtts import gTTS
import pygame
import time
from datetime import datetime  
#Setup Groq
client=Groq(api_key=os.getenv("GROQ_API_KEY"))
#memory: store last 3 messages
messages=[
    {"role": "system", 
     "content": "You are Prof. Robo, a helpful and friendly AI assistant built B.tech project demo. Answer clearly in 60 words. Be technical but easy to understand."}
]
#chat history file
def save_to_file(question, answer):
    with open("chat_history.txt", "a", encoding="utf-8") as f:
        time=datetime.now().strftime("%Y-%m-%d %H:%M")
        f.write(f"[{time}] You: {question}\n")
        f.write(f"[{time}] Prof. Robo: {answer}\n\n")
#Safety filter
def is_safe(text):
    bad_words=["kill", "bomb", "suicide", "drug", "hack", "weapon"]
    text_lower = text.lower()
    for word in bad_words:
        if word in text_lower:
            return False
        return True
r = sr.Recognizer()
pygame.mixer.init()
print("Prof. Robo Day 6 Ready. Say 'quit' to exit.")
while True:
    try:
        #1. LISTEN with Error Handling
        with sr.Microphone() as source:
            print("\nProf. Robo: Listening... Ask me a question")
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=10, phrase_time_limit=30)   
        try:
            question=r.recognize_google(audio)
            print(f"You: {question}")
        except sr.UnknownValueError:     
            print("Prof. Robo: Sorry bro, I didn't catch that. Please speak again.") 
            continue
        except sr.RequestError:
            print("Prof. Robo: Speech service down. Check your internet.")
            continue
        #2. CHECK for Quit
        if "quit" in question.lower():
            print("prof. Robo: Goodbye bro! See you tomorrow.")
            break
        #3. SAFETY CHECK
        if not is_safe(question):
            print("Prof. Robo: Sorry, I can't answer that question. Ask something else.")
            continue
        #4. ADD TO MEMORY
        messages.append({"role": "user", "content": question})
        # Keep only last 6 messages=3 Q&A pairs
        if len(messages) > 7:
            messages.pop(1)
            messages.pop(1)
        #5. ASK GROQ with Error Handling
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                temperature=0.7,
                max_tokens=300,
                stream=True
            )    
        except Exception as e:
            print(f"Prof. Robo: Oops, can't reach AI. Check API key or internet connection.") 
            print(f"Error: {e}")
            messages.pop() # Remove last user message if failed
            continue 
        #6. STREAM + COLLECT ANSWER
        print("Prof. Robo:", end="", flush=True)
        full_answer = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                print(text, end="", flush=True)
                full_answer += text
        print()
        #7. SAVE TO MEMORY & FILE
        messages.append({"role": "assistant", "content": full_answer})
        save_to_file(question, full_answer)
        #8. SPEAK with playsound
        try:
            tts = gTTS(text=full_answer, lang='en', slow=False)
            tts.save("reply.mp3")
            pygame.mixer.init()
            pygame.mixer.music.load("reply.mp3")
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            os.remove("reply.mp3")    
        except Exception as e:
            print(f"Prof. Robo: Can't speak right now. Here's the answer: {full_answer}")
    except KeyboardInterrupt:
        print("\nProf. Robo: Stopped by user. Bye bro!")
        break  
    except Exception as e:
        print(f"Prof. Robo: Unexpected error. But I'm still alive Error: {e}")
        continue      
            
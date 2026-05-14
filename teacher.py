from openai import OpenAI
import os
from dotenv import load_dotenv  
load_dotenv()
# Initialize Groq client
client=OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
print("🤖 Prof. Robo: Hello! I am your AI teacher.")
print("Ask me any question. Type 'exit' to quit.\n")

#Keep running until user types exit
while True:
    user_question=input("your question:")

    #check if user wants to exit
    if user_question.lower()=='exit':
        print("Prof. Robo: class ended. Goodbye! 👋")
        break

    # Call Groq API
    response=client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content":"You are Prof. Robo, a knowledgeable and friendly teacher. Explain any topic in simple simple with examples. Keep answers short and clear."
            },
            {
                "role": "user",
                "content": user_question
            }
        ]
    )

    #Display answer
    print("\nProf. Robo:", response.choices[0].message.content)
    print("-"*50)
          

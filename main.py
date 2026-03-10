import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq

from app.retrieval import search_similar

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class ChatRequest(BaseModel):
    question: str

@app.on_event("startup")
async def startup_event():
    # Only import here to avoid circular dependencies if any
    from ingest import async_main as run_ingestion
    import asyncio
    import logging
    
    # Run ingestion in the background so the server can start immediately
    logging.info("Triggering automated ingestion in the background...")
    asyncio.create_task(run_ingestion())

@app.get("/")
def get_ui():
    return FileResponse("chatbot_ui.html")

@app.post("/chat")
def chat(request: ChatRequest):
    results = search_similar(request.question, top_k=15)

    if not results:
        return {"answer": "I couldn't find relevant information about that in my knowledge base. Please try rephrasing your question.", "sources": []}

    # Build context with department labels
    context_parts = []
    for content, dept, url, score in results:
        context_parts.append(f"[Source: {dept} | {url}]\n{content}")
    context = "\n\n---\n\n".join(context_parts)

    sources = list(set([r[2] for r in results]))

    prompt = f"""You are a knowledgeable, professional, and friendly assistant for YCCE (Yeshwantrao Chavan College of Engineering), Nagpur.

**CRITICAL INSTRUCTION ON FORMATTING**: 
You MUST format your responses beautifully using rich Markdown. 
- Use **bold text** for emphasis, especially for names, courses, numbers, and key terms.
- Use bullet points (`-`) or numbered lists whenever you are listing 2 or more items (e.g., courses, faculty, features).
- Use **Markdown tables** (`| Column A | Column B |`) whenever the data is structured, such as Fee structures, Faculty lists, or schedules. 
- Use headers (`###`) to separate different parts of a long answer.

**CORE RULES**:
If the user says a greeting (like "hi", "hello") or a conversational message, respond warmly and politely without needing the context.
Otherwise, answer the question using ONLY the context below. Be specific and accurate.
- If asked about a person (HoD, faculty), look for their name in the context.
- If asked about fees, give exact figures with the ₹ symbol and put them in a table if multiple fees exist.
- If the context truly doesn't contain the answer, say "This information is not available in my current knowledge base."
- NEVER hallucinate or make up information.

Context:
{context}

Question: {request.question}

Answer:"""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.2,
        )
        answer = response.choices[0].message.content.strip()
        return {"answer": answer, "sources": sources}
    except Exception as e:
        import logging
        logging.error(f"Groq API Error: {e}")
        return {"answer": f"⚠️ **AI Service Error**: {str(e)}", "sources": sources}
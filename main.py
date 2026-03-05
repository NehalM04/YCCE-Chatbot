@app.post("/chat")
def chat(request: ChatRequest):
    results = search_similar(request.question, top_k=6)

    if not results:
        return {"answer": "I couldn't find relevant information about that in my knowledge base. Please try rephrasing your question.", "sources": []}

    # Build context with department labels
    context_parts = []
    for content, dept, url, score in results:
        context_parts.append(f"[Source: {dept} | {url}]\n{content}")
    context = "\n\n---\n\n".join(context_parts)

    sources = list(set([r[2] for r in results]))

    prompt = f"""You are a knowledgeable assistant for YCCE (Yeshwantrao Chavan College of Engineering), Nagpur.

Answer the question using ONLY the context below. Be specific and accurate.
- If asked about a person (HoD, faculty), look for their name in the context.
- If asked about courses, list them clearly.
- If asked about fees, give exact figures with ₹ symbol.
- If the context truly doesn't contain the answer, say "This information is not available in my current knowledge base."
- Never make up information.

Context:
{context}

Question: {request.question}

Answer:"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
        temperature=0.2,
    )

    answer = response.choices[0].message.content.strip()
    return {"answer": answer, "sources": sources}
import requests
import json

def test_chat(question: str):
    print(f"Question: {question}")
    url = "http://127.0.0.1:8000/chat"
    try:
        resp = requests.post(url, json={"question": question}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        print("\nAnswer:")
        print(data.get("answer"))
        print("\nSources:")
        print(data.get("sources"))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    import sys
    q = "Who is the HOD of Computer Technology?"
    if len(sys.argv) > 1:
        q = " ".join(sys.argv[1:])
    test_chat(q)

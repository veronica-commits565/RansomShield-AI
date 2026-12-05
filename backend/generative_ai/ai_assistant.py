from backend.generative_ai.gemini_config import generate_response
from backend.rag.retrieval import retrieve_context


def ask_assistant(question):
    docs = retrieve_context(question)
    context = "\n".join(doc["text"] for doc in docs)
    prompt = f"You are RansomShield AI, a student cybersecurity assistant. Be clear, practical and cautious. Do not claim an alert proves ransomware.\nKnowledge context:\n{context}\nQuestion: {question}"
    answer, error = generate_response(prompt)
    mode = "Gemini" if answer else "Offline guidance"
    if not answer:
        answer = ("RansomShield AI is running in offline assistant mode. "
                  "Ransomware is malware that can block access to files, often by encrypting them. "
                  "Look for patterns such as rapid modifications, mass renaming, deletion bursts and suspicious filename extensions. "
                  "Legitimate backups and bulk file operations can look similar. Preserve logs and verify a clean backup before recovery.")
    return {"answer": answer, "sources": [d["source"] for d in docs], "mode": mode, "provider_error": error}

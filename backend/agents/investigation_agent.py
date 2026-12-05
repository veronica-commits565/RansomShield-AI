from backend.rag.retrieval import retrieve_context


def investigation_agent(question):
    results = retrieve_context(question)
    if not results:
        results = [{"text": "No local knowledge-base documents were found. Review the event pattern and consult trusted incident-response guidance.", "source": "Built-in guidance"}]
    return {"investigation_results": results}

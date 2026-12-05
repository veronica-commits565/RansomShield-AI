import os

def load_documents(folder):
    documents = []

    for root, dirs, files in os.walk(folder):
        for file in files:
            if file.endswith((".txt", ".md")):
                path = os.path.join(root, file)

                with open(path, "r", encoding="utf-8") as f:
                    documents.append({
                        "text": f.read(),
                        "source": path
                    })

    return documents
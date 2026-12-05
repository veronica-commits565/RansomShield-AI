from sklearn.metrics.pairwise import cosine_similarity

class VectorStore:

    def __init__(self):
        self.documents = []
        self.embeddings = None

    def add_documents(self, documents, embeddings):

        self.documents = documents
        self.embeddings = embeddings

    def search(self, query_vector, top_k=3):

        if self.embeddings is None:
            return []

        scores = cosine_similarity(
            query_vector,
            self.embeddings
        )[0]

        indexes = scores.argsort()[::-1][:top_k]

        return [
            self.documents[i]
            for i in indexes
            if scores[i] > 0
        ]
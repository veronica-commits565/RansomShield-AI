from sklearn.feature_extraction.text import TfidfVectorizer

class EmbeddingModel:
    def __init__(self):
        self.model = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.fitted = False

    def create_embeddings(self, texts):
        matrix = self.model.fit_transform(texts)
        self.fitted = True
        return matrix

    def query_embedding(self, query):
        if not self.fitted:
            raise RuntimeError("Knowledge base has not been indexed")
        return self.model.transform([query])

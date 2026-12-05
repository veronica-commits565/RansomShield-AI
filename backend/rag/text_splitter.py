def split_text(text, chunk_size=500, overlap=50):
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0")
    words = text.split()
    chunks, current = [], []
    size = 0
    for word in words:
        if size + len(word) + 1 > chunk_size and current:
            chunks.append(" ".join(current))
            keep = []
            while current and sum(map(len, keep)) + len(keep) + len(current[-1]) <= overlap:
                keep.insert(0, current.pop())
            current, size = keep, sum(map(len, keep)) + max(0, len(keep) - 1)
        current.append(word)
        size += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks

"""BM25 retrieval over KTS policy documents."""
# AI-assisted (ChatGPT); generated for this project and tested locally.
import math
import re
import sys
from collections import Counter
from pathlib import Path

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "to", "of", "and", "or", "in", "on", "for", "my", "i", "me", "you", "your", "we", "our", "it", "this", "that", "do", "does", "what", "how", "can", "with", "be", "if", "at", "by", "from"
}


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", str(text).lower()) if w not in STOPWORDS]


def load_chunks(docs_dir="docs"):
    chunks = []
    for path in sorted(Path(docs_dir).glob("*.md"), key=lambda p: p.name):
        text = path.read_text(encoding="utf-8")
        number = 0
        for block in re.split(r"\n\s*\n", text):
            block = block.strip()
            if not block or block.startswith("#"):
                continue
            number += 1
            chunks.append({"id": f"{path.name}#{number}", "source": path.name, "text": block})
    return chunks


class PolicySearch:
    def __init__(self, docs_dir="docs"):
        self.chunks = load_chunks(docs_dir)
        self.words = [tokenize(c["text"]) for c in self.chunks]
        self.lengths = [len(w) for w in self.words]
        self.avgdl = sum(self.lengths) / len(self.lengths) if self.lengths else 0
        self.df = Counter(word for words in self.words for word in set(words))

    def search(self, query, k=3):
        if k <= 0 or not self.chunks:
            return []
        qwords = set(tokenize(query))
        n = len(self.chunks)
        scored = []
        for chunk, words, dl in zip(self.chunks, self.words, self.lengths):
            counts = Counter(words)
            score = 0.0
            for word in qwords:
                tf = counts[word]
                if not tf:
                    continue
                df = self.df[word]
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                denom = tf + 1.5 * (1 - 0.75 + 0.75 * dl / self.avgdl) if self.avgdl else 1
                score += idf * tf * (1.5 + 1) / denom
            if score > 0:
                scored.append({**chunk, "score": round(score, 3)})
        scored.sort(key=lambda item: (-item["score"], item["id"]))
        return scored[:k]


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Search KTS policy documents")
    parser.add_argument("question", nargs="?")
    args = parser.parse_args(argv)
    if not args.question:
        print('Usage: python rag.py "<question>"', file=sys.stderr)
        return 1
    for hit in PolicySearch().search(args.question):
        print(f"{hit['score']:.3f} {hit['id']} {hit['text'][:70]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

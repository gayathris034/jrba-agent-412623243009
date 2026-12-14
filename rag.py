
"""BM25 retrieval over KTS policy documents."""
# AI-assisted (ChatGPT); generated for this project and tested locally.

import math
import re
import sys
from collections import Counter
from pathlib import Path

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "to", "of", "and", "or",
    "in", "on", "for", "my", "i", "me", "you", "your", "we", "our",
    "it", "this", "that", "do", "does", "what", "how", "can", "with",
    "be", "if", "at", "by", "from"
}


def tokenize(text):
    return [
        w for w in re.findall(r"[a-z0-9]+", str(text).lower())
        if w not in STOPWORDS
    ]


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

            chunks.append({
                "id": f"{path.name}#{number}",
                "source": path.name,
                "text": block
            })

    return chunks


class PolicySearch:
    def __init__(self, docs_dir="docs"):
        self.chunks = load_chunks(docs_dir)
        self.words = [tokenize(c["text"]) for c in self.chunks]
        self.lengths = [len(w) for w in self.words]

        self.avgdl = (
            sum(self.lengths) / len(self.lengths)
            if self.lengths else 0
        )

        self.df = Counter(
            word
            for words in self.words
            for word in set(words)
        )

    def search(self, query, k=3):
        if k <= 0 or not self.chunks:
            return []

        qwords = set(tokenize(query))
        n = len(self.chunks)

        # Detect queries asking about menu prices.
        price_intent = bool(
            re.search(
                r"\b(price|prices|cost|costs|how much)\b",
                query.lower()
            )
        )

        scored = []

        for chunk, words, dl in zip(
            self.chunks, self.words, self.lengths
        ):
            counts = Counter(words)
            score = 0.0

            for word in qwords:
                tf = counts[word]

                if not tf:
                    continue

                df = self.df[word]

                idf = math.log(
                    1 + (n - df + 0.5) / (df + 0.5)
                )

                denom = (
                    tf + 1.5 * (
                        1 - 0.75 + 0.75 * dl / self.avgdl
                    )
                    if self.avgdl else 1
                )

                score += idf * tf * (1.5 + 1) / denom

            # Prioritise the menu document for price-related questions.
            if price_intent and chunk["source"] == "menu_and_prices.md":
                score += 2.0

            if score > 0:
                scored.append({
                    **chunk,
                    "score": round(score, 3)
                })

        scored.sort(
            key=lambda item: (-item["score"], item["id"])
        )

        return scored[:k]


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "refund for late delivery"

    for result in PolicySearch().search(query):
        print(
            f"{result['score']:.3f} "
            f"{result['id']} => {result['text']}"
        )

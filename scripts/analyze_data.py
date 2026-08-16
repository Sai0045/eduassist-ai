"""Corpus profiling and exploratory text analysis script for EduAssist AI."""

import sys
import json
from pathlib import Path
from typing import List, Dict, Any

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.ingestion.loaders import DocumentLoader
from app.ingestion.cleaner import TextCleaner
from app.ingestion.chunker import TextChunker


def analyze_corpus():
    """Perform exploratory data analysis on the knowledge corpus."""
    doc_dir = settings.DOCUMENTS_DIR
    print("=" * 70)
    print("       EDUASSIST AI - KNOWLEDGE BASE CORPUS ANALYSIS")
    print("=" * 70)
    print(f"Target Directory : {doc_dir}")

    files = []
    for ext in settings.ALLOWED_EXTENSIONS:
        files.extend(list(doc_dir.glob(f"*.{ext}")))

    if not files:
        print("\n[!] No documents found in directory. Please run scripts/ingest_samples.py first.")
        return

    print(f"Total Raw Files  : {len(files)}")
    print("-" * 70)

    chunker = TextChunker()
    doc_stats = []
    all_chunks = []
    total_raw_chars = 0
    total_raw_words = 0

    for file_path in files:
        pages = DocumentLoader.load_file(file_path)
        raw_text_combined = " ".join(p["text"] for p in pages)
        cleaned_pages = []
        for p in pages:
            c_text = TextCleaner.clean(p["text"])
            cleaned_pages.append({**p, "text": c_text})

        chunks = chunker.chunk_all_pages(cleaned_pages)
        all_chunks.extend(chunks)

        char_len = sum(len(p["text"]) for p in cleaned_pages)
        word_len = sum(len(p["text"].split()) for p in cleaned_pages)
        total_raw_chars += char_len
        total_raw_words += word_len

        doc_stats.append({
            "name": file_path.name,
            "type": file_path.suffix.upper().lstrip('.'),
            "pages": len(pages),
            "chars": char_len,
            "words": word_len,
            "chunks": len(chunks)
        })

    # Print Table
    print(f"{'Document Name':<35} | {'Type':<6} | {'Pages':<5} | {'Words':<7} | {'Chunks':<6}")
    print("-" * 70)
    for stat in doc_stats:
        print(f"{stat['name']:<35} | {stat['type']:<6} | {stat['pages']:<5} | {stat['words']:<7} | {stat['chunks']:<6}")

    print("-" * 70)
    print(f"{'TOTALS':<35} | {'-':<6} | {sum(s['pages'] for s in doc_stats):<5} | {total_raw_words:<7} | {len(all_chunks):<6}")
    print("=" * 70)

    # Chunk Statistics
    if all_chunks:
        chunk_lens = [c["char_count"] for c in all_chunks]
        chunk_words = [c["word_count"] for c in all_chunks]
        avg_chunk_len = sum(chunk_lens) / len(chunk_lens)
        min_chunk_len = min(chunk_lens)
        max_chunk_len = max(chunk_lens)
        avg_chunk_words = sum(chunk_words) / len(chunk_words)

        print("\nCHUNK METRICS & DISTRIBUTION:")
        print(f"* Total Chunks Generated    : {len(all_chunks)}")
        print(f"* Configured Chunk Size     : {settings.CHUNK_SIZE} characters")
        print(f"* Configured Chunk Overlap  : {settings.CHUNK_OVERLAP} characters")
        print(f"* Average Chunk Character Length : {avg_chunk_len:.1f} chars")
        print(f"* Min Chunk Length          : {min_chunk_len} chars")
        print(f"* Max Chunk Length          : {max_chunk_len} chars")
        print(f"* Average Words per Chunk   : {avg_chunk_words:.1f} words")

    # Vocabulary & Lexical Metrics
    all_text = " ".join(c["text"].lower() for c in all_chunks)
    import re
    tokens = re.findall(r'\b[a-zA-Z]{3,}\b', all_text)
    unique_tokens = set(tokens)
    print("\nLEXICAL PROFILE:")
    print(f"* Total Lexical Tokens      : {len(tokens)}")
    print(f"* Unique Vocabulary Words   : {len(unique_tokens)}")
    print(f"* Lexical Diversity (TTR)   : {(len(unique_tokens) / len(tokens) if tokens else 0):.3f}")

    # Top Frequent Terms
    from collections import Counter
    stopwords = {"the", "and", "for", "with", "from", "that", "this", "are", "will", "all", "must", "per", "any", "not", "have", "been"}
    filtered_tokens = [t for t in tokens if t not in stopwords]
    top_terms = Counter(filtered_tokens).most_common(8)
    print("\nTOP DOMAIN TERMS:")
    for term, count in top_terms:
        print(f"  - {term:<15}: {count} occurrences")

    print("=" * 70)
    print("[OK] Analysis completed successfully.\n")


if __name__ == "__main__":
    analyze_corpus()

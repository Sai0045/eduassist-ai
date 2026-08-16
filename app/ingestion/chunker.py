"""Semantic text chunker with sliding overlap and structural metadata."""

from typing import List, Dict, Any
from app.config import settings


class TextChunker:
    """Chunks cleaned text into overlapping segments preserving semantic context."""

    def __init__(
        self,
        chunk_size: int = settings.CHUNK_SIZE,
        chunk_overlap: int = settings.CHUNK_OVERLAP
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be strictly less than chunk_size")

    def chunk_document_page(
        self,
        page_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Split a page/document dict into enriched chunk objects.
        Expected input keys: 'text', 'document_name', 'page_number', 'file_type'
        """
        raw_text = page_data.get("text", "")
        doc_name = page_data.get("document_name", "unknown")
        page_no = page_data.get("page_number", 1)
        file_type = page_data.get("file_type", "txt")

        if not raw_text or not raw_text.strip():
            return []

        text_chunks = self._recursive_split(raw_text, self.chunk_size, self.chunk_overlap)
        chunks = []

        for idx, chunk_text in enumerate(text_chunks):
            chunk_id = f"{doc_name}_p{page_no}_c{idx+1:03d}"
            chunks.append({
                "chunk_id": chunk_id,
                "document_name": doc_name,
                "page_number": page_no,
                "file_type": file_type,
                "chunk_index": idx,
                "text": chunk_text,
                "char_count": len(chunk_text),
                "word_count": len(chunk_text.split())
            })

        return chunks

    def chunk_all_pages(self, pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Chunk a list of document pages."""
        all_chunks = []
        for page in pages:
            page_chunks = self.chunk_document_page(page)
            all_chunks.extend(page_chunks)
        return all_chunks

    def _recursive_split(self, text: str, max_size: int, overlap: int) -> List[str]:
        """Hierarchical splitting by paragraph, then sentence, then words."""
        if len(text) <= max_size:
            return [text.strip()] if text.strip() else []

        separators = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]
        return self._split_text_with_separators(text, max_size, overlap, separators)

    def _split_text_with_separators(
        self,
        text: str,
        max_size: int,
        overlap: int,
        separators: List[str]
    ) -> List[str]:
        if not separators or len(text) <= max_size:
            if not text.strip():
                return []
            if len(text) <= max_size:
                return [text.strip()]
            # Hard character cut if no separators left
            chunks = []
            start = 0
            while start < len(text):
                end = start + max_size
                chunks.append(text[start:end].strip())
                start += max_size - overlap
            return [c for c in chunks if c]

        sep = separators[0]
        remaining_seps = separators[1:]

        if sep == "":
            splits = list(text)
        else:
            splits = text.split(sep)

        chunks = []
        current_chunk = []
        current_length = 0

        for segment in splits:
            seg_len = len(segment) + (len(sep) if current_chunk else 0)

            if current_length + seg_len > max_size and current_chunk:
                merged = sep.join(current_chunk).strip()
                if merged:
                    chunks.append(merged)

                # Keep overlap from the end of current_chunk
                overlap_accum = []
                overlap_len = 0
                for item in reversed(current_chunk):
                    if overlap_len + len(item) <= overlap:
                        overlap_accum.insert(0, item)
                        overlap_len += len(item) + len(sep)
                    else:
                        break
                current_chunk = list(overlap_accum)
                current_length = sum(len(x) for x in current_chunk) + (len(sep) * (len(current_chunk) - 1) if current_chunk else 0)

            # If a single segment is itself larger than max_size, split with smaller separator
            if len(segment) > max_size:
                sub_splits = self._split_text_with_separators(segment, max_size, overlap, remaining_seps)
                chunks.extend(sub_splits)
                current_chunk = []
                current_length = 0
            else:
                current_chunk.append(segment)
                current_length += len(segment) + (len(sep) if len(current_chunk) > 1 else 0)

        if current_chunk:
            final_merged = sep.join(current_chunk).strip()
            if final_merged:
                chunks.append(final_merged)

        return chunks

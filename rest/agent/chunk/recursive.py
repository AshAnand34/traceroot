from typing import List, Optional

# Approximate the chunk size for number of tokens
CHUNK_SIZE = 200_000
OVERLAP_SIZE = 5_000


def _split_text(text: str, separators: List[str]) -> List[str]:
    """Split text by a list of separators."""
    final_chunks = []
    # Get appropriate separator to use
    separator = separators[-1]
    for s in separators:
        if s == "":
            separator = s
            break
        if s in text:
            separator = s
            break
    # Now that we have the separator, split the text
    if separator:
        chunks = text.split(separator)
    else:
        chunks = list(text)
    # Now cleanup the chunks
    for i, chunk in enumerate(chunks):
        if i % 2 == 1:
            chunk = separator + chunk
        final_chunks.append(chunk)
    return final_chunks


class RecursiveCharacterTextSplitter:
    """Recursively splits text into chunks."""

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = OVERLAP_SIZE,
        separators: Optional[List[str]] = None,
    ):
        """Initialize the splitter."""
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._separators = separators or ["\r\n", "\n", " ", ""]

    def split_text(self, text: str) -> List[str]:
        """Split text into chunks."""
        return self._split_text(text, self._separators)

    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        """Split text by a list of separators."""
        final_chunks = []
        # Get appropriate separator to use
        separator = separators[-1]
        for s in separators:
            if s == "":
                separator = s
                break
            if s in text:
                separator = s
                break
        # Now that we have the separator, split the text
        if separator:
            splits = text.split(separator)
        else:
            splits = list(text)
        # Now merge the splits, respecting chunk size
        good_splits = []
        _good_splits = []
        for s in splits:
            if len(s) < self._chunk_size:
                _good_splits.append(s)
            else:
                if _good_splits:
                    merged_text = self._merge_splits(_good_splits, separator)
                    final_chunks.extend(merged_text)
                    _good_splits = []
                other_info = self.split_text(s)
                final_chunks.extend(other_info)
        if _good_splits:
            merged_text = self._merge_splits(_good_splits, separator)
            final_chunks.extend(merged_text)
        return final_chunks

    def _merge_splits(self, splits: List[str], separator: str) -> List[str]:
        # We now want to combine these smaller pieces into medium size
        # chunks to send to the LLM.
        docs = []
        current_doc = []
        total = 0
        for d in splits:
            if total + len(d) > self._chunk_size:
                if total > 0:
                    doc = separator.join(current_doc)
                    if doc:
                        docs.append(doc)
                    # Keep on popping if:
                    # - we have a larger chunk than in the chunk overlap
                    # - we still have any chunks and the length is long
                    while total > self._chunk_overlap or (
                        total > 0 and total + len(d) > self._chunk_size and total > 0
                    ):
                        total -= len(current_doc[0]) + len(separator)
                        current_doc = current_doc[1:]
            current_doc.append(d)
            total += len(d) + len(separator)
        doc = separator.join(current_doc)
        if doc:
            docs.append(doc)
        return docs

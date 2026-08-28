import io
from typing import List
from pypdf import PdfReader 


class PDFProcessor:
    @staticmethod
    def extract_text(pdf_bytes: bytes) -> str:
        pdf_stream = io.BytesIO(pdf_bytes)
        
        reader = PdfReader(pdf_stream)
        text_content = []
        
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text_content.append(extracted)
                
        return "\n".join(text_content)

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 100) -> List[str]:
        words = text.split()
        if not words:
            return []

        chunks = []
        step = chunk_size - chunk_overlap
        if step <= 0:
            step = chunk_size

        for i in range(0, len(words), step):
            chunk = " ".join(words[i : i + chunk_size])
            chunks.append(chunk)

        return chunks
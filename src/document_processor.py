import PyPDF2
import re
from typing import List, Dict
import tiktoken


class DocumentProcessor:
    """Handles PDF processing and text chunking"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.encoding_for_model("gpt-4")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += f"\n--- Oldal {page_num + 1} ---\n{page_text}"
                
                return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            raise
    
    def clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep Hungarian accents
        text = re.sub(r'[^\w\s\-.,;:!?áéíóöőúüűÁÉÍÓÖŐÚÜŰ]', ' ', text)
        # Remove multiple spaces
        text = re.sub(r' +', ' ', text)
        return text.strip()
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        return len(self.encoding.encode(text))
    
    def chunk_text(self, text: str) -> List[Dict[str, any]]:
        """
        Split text into chunks with semantic boundaries
        Returns list of dicts with chunk text and metadata
        """
        # Split by sentences first
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_id = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_tokens = self.count_tokens(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                chunks.append({
                    'id': f"chunk_{chunk_id}",
                    'text': current_chunk.strip(),
                    'tokens': current_tokens,
                    'chunk_index': chunk_id
                })
                chunk_id += 1
                
                # Start new chunk with overlap
                # Take last few sentences for overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + " " + sentence
                current_tokens = self.count_tokens(current_chunk)
            else:
                current_chunk += " " + sentence
                current_tokens += sentence_tokens
        
        # Add last chunk
        if current_chunk:
            chunks.append({
                'id': f"chunk_{chunk_id}",
                'text': current_chunk.strip(),
                'tokens': current_tokens,
                'chunk_index': chunk_id
            })
        
        return chunks
    
    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text from the end of current chunk"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        overlap = ""
        tokens = 0
        
        # Take sentences from the end until we reach overlap size
        for sentence in reversed(sentences):
            sentence_tokens = self.count_tokens(sentence)
            if tokens + sentence_tokens > self.chunk_overlap:
                break
            overlap = sentence + " " + overlap
            tokens += sentence_tokens
        
        return overlap.strip()
    
    def process_document(self, pdf_path: str) -> List[Dict[str, any]]:
        """Complete document processing pipeline"""
        print(f"Processing document: {pdf_path}")
        
        # Extract text
        print("Extracting text from PDF...")
        raw_text = self.extract_text_from_pdf(pdf_path)
        
        # Clean text
        print("Cleaning text...")
        cleaned_text = self.clean_text(raw_text)
        
        # Chunk text
        print("Chunking text...")
        chunks = self.chunk_text(cleaned_text)
        
        print(f"Created {len(chunks)} chunks")
        print(f"Average chunk size: {sum(c['tokens'] for c in chunks) / len(chunks):.0f} tokens")
        
        return chunks

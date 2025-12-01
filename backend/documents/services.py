"""
Document processing services: PDF extraction, chunking, OCR.
"""
import os
import PyPDF2
import pdfplumber
from typing import List, Tuple
import tiktoken


def extract_text_from_pdf(pdf_path: str) -> Tuple[str, int]:
    """
    Extract text from PDF file.
    Returns: (extracted_text, page_count)
    """
    text_parts = []
    page_count = 0
    
    try:
        # Try pdfplumber first (better for text extraction)
        with pdfplumber.open(pdf_path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        # Fallback to PyPDF2
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
        except Exception as e2:
            raise Exception(f"Failed to extract text from PDF: {str(e2)}")
    
    full_text = '\n\n'.join(text_parts)
    return full_text, page_count


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[Tuple[str, int, int]]:
    """
    Split text into chunks with overlap.
    Returns: List of (chunk_text, start_char, end_char)
    """
    # Use tiktoken for token counting
    encoding = tiktoken.get_encoding("cl100k_base")
    
    chunks = []
    tokens = encoding.encode(text)
    
    start_idx = 0
    chunk_index = 0
    
    while start_idx < len(tokens):
        # Get chunk
        end_idx = min(start_idx + chunk_size, len(tokens))
        chunk_tokens = tokens[start_idx:end_idx]
        chunk_text = encoding.decode(chunk_tokens)
        
        # Find character positions in original text
        # Approximate: find the text segment
        char_start = text.find(chunk_text[:100]) if len(chunk_text) > 100 else 0
        char_end = char_start + len(chunk_text)
        
        chunks.append((chunk_text, char_start, char_end))
        
        # Move start with overlap
        start_idx = end_idx - overlap
        chunk_index += 1
        
        if start_idx >= len(tokens):
            break
    
    return chunks


def extract_legal_entities(text: str) -> dict:
    """
    Extract legal entities: sections, acts, case names, etc.
    This is a basic implementation - can be enhanced with NER models.
    """
    import re
    
    entities = {
        'sections': [],
        'acts': [],
        'case_names': [],
    }
    
    # Extract sections (e.g., "Section 420 IPC", "Section 138 of NI Act")
    section_pattern = r'Section\s+(\d+)\s+(?:of\s+)?([A-Z\s]+(?:Act|Code|IPC))?'
    sections = re.findall(section_pattern, text, re.IGNORECASE)
    entities['sections'] = [f"Section {s[0]} {s[1] if s[1] else ''}".strip() for s in sections]
    
    # Extract Acts (e.g., "Indian Penal Code", "Code of Criminal Procedure")
    act_pattern = r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Act|Code|Ordinance))'
    acts = re.findall(act_pattern, text)
    entities['acts'] = list(set(acts))
    
    # Extract case names (e.g., "XYZ vs State", "ABC v. DEF")
    case_pattern = r'([A-Z][a-zA-Z\s]+)\s+(?:vs|v\.|versus)\s+([A-Z][a-zA-Z\s]+)'
    cases = re.findall(case_pattern, text)
    entities['case_names'] = [f"{c[0]} vs {c[1]}" for c in cases]
    
    return entities


from docx import Document
from pathlib import Path
import datetime
import re

def clean_markdown(text: str) -> str:
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    return text

def generate_word_document(content: str, filename: str = "output.docx") -> str:
    doc = Document()
    doc.add_heading("Generated Document", 0)
    content = clean_markdown(content)
    for para in content.split('\n\n'):
        if para.strip():
            doc.add_paragraph(para.strip())
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)
    filepath = output_dir / filename
    doc.save(filepath)
    return str(filepath)

def mock_research(query: str) -> str:
    return f"Research results for '{query}': [mock data]"
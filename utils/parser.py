from pypdf import PdfReader

def extract_text(file):
    text = ""
    pdf = PdfReader(file)
    
    for page in pdf.pages:
        content = page.extract_text()
        if content:
            text += content
    
    return text.lower()
import fitz  # PyMuPDF
import logging
import re

logger = logging.getLogger("career_compass.pdf_extractor")

class PDFExtractorService:
    @staticmethod
    def extract_text_from_bytes(file_bytes: bytes) -> str:
        """Extracts text from raw PDF file bytes."""
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text()
            
            cleaned_text = PDFExtractorService.clean_text(text)
            return cleaned_text
        except Exception as e:
            logger.error(f"Error extracting text from PDF bytes: {e}", exc_info=True)
            raise ValueError(f"Failed to parse PDF document: {str(e)}")

    @staticmethod
    def extract_text_from_file(file_path: str) -> str:
        """Extracts text from a PDF file path."""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
                
            cleaned_text = PDFExtractorService.clean_text(text)
            return cleaned_text
        except Exception as e:
            logger.error(f"Error extracting text from PDF file: {e}", exc_info=True)
            raise ValueError(f"Failed to open/parse PDF file: {str(e)}")

    @staticmethod
    def clean_text(text: str) -> str:
        """Sanitizes raw extracted text by removing extra spaces, line breaks, and non-ASCII artifacts."""
        if not text:
            return ""
            
        # Standardize linebreaks
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        
        # Replace multiple spaces with single space
        text = re.sub(r"[ \t]+", " ", text)
        
        # Replace 3 or more consecutive newlines with 2 newlines (preserve paragraphs)
        text = re.sub(r"\n{3,}", "\n\n", text)
        
        # Remove control characters / keep printable ASCII + common punctuation
        text = re.sub(r"[^\x00-\x7F\u2022\u2013\u2014]", "", text)  # Keep bullets and dashes
        
        return text.strip()

# Singleton instance
pdf_extractor_service = PDFExtractorService()

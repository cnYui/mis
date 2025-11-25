import mammoth
import os

class DocumentConverter:
    def __init__(self):
        self.supported_formats = ['.docx', '.doc']

    def is_supported_format(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in self.supported_formats

    async def convert_from_file(self, file_content):
        """
        Convert a file-like object (bytes or BytesIO) to Markdown.
        """
        try:
            import io
            # Ensure we have a BytesIO object
            if isinstance(file_content, bytes):
                file_content = io.BytesIO(file_content)
            
            # Convert to Markdown
            result = mammoth.convert_to_markdown(file_content)
            markdown = result.value
            messages = result.messages
            
            return {
                "success": True,
                "markdown": markdown,
                "messages": [m.message for m in messages]
            }
        except Exception as e:
            raise Exception(f"Document conversion failed: {str(e)}")

    def clean_text(self, text):
        """
        Clean up the text (remove excessive newlines, etc.)
        """
        import re
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()

document_converter = DocumentConverter()

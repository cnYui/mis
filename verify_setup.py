import sys
import os

print("🔍 Verifying setup...")

try:
    import fastapi
    import uvicorn
    import docx
    import mammoth
    import openai
    import pydantic
    import dotenv
    
    print("✅ All dependencies are installed.")
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

try:
    # Add current directory to path
    sys.path.append(os.getcwd())
    
    from api.index import app
    from api.services.ai_service import ai_service
    from api.services.document_converter import document_converter
    
    print("✅ Application modules imported successfully.")
    print("🚀 Ready to run!")
    
except Exception as e:
    print(f"❌ Application import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

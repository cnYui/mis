import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self):
        self.api_key = os.getenv("AI_API_KEY", "AIzaSyASnWbo0cy9-CBQWF0hEUs3tqU24rHRykI")
        self.model_name = os.getenv("AI_MODEL", "gemini-2.5-pro")
        
        if not self.api_key:
            raise ValueError("AI_API_KEY is not set")

        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        
        print(f"🤖 AI Service Initialized (Model: {self.model_name})")

    def call_api_with_messages(self, messages, temperature=1.0, max_tokens=None):
        """
        Call the Gemini API with a list of messages.
        Messages format: [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        
        Note: For Gemini 3, temperature should remain at default 1.0
        """
        try:
            print(f"🤖 Calling Gemini API with {len(messages)} messages...")
            
            # Combine system and user messages
            # Gemini doesn't have explicit "system" role, so we prepend system message to user message
            full_prompt = ""
            for msg in messages:
                if msg["role"] == "system":
                    full_prompt += f"{msg['content']}\n\n"
                elif msg["role"] == "user":
                    full_prompt += msg["content"]
            
            # Generate content with Gemini 3 configuration
            # thinking_level defaults to 'high' for complex reasoning tasks
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,  # Keep at 1.0 for Gemini 3
                    max_output_tokens=max_tokens or 8192,  # Gemini 2.5 Pro max limit
                )
            )
            
            content = response.text
            print(f"✅ API Call Successful (Response length: {len(content)} chars)")
            return content
            
        except Exception as e:
            print(f"❌ API Call Failed: {str(e)}")
            raise e

ai_service = AIService()

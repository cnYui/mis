import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self):
        self.api_key = os.getenv("AI_API_KEY")
        self.base_url = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
        self.model_name = os.getenv("AI_MODEL", "deepseek-chat")
        
        if not self.api_key:
            raise ValueError("AI_API_KEY is not set")

        # Configure OpenAI client (compatible with DeepSeek)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        print(f"🤖 AI Service Initialized (Model: {self.model_name}, Base URL: {self.base_url})")

    def call_api_with_messages(self, messages, temperature=1.0, max_tokens=None, max_retries=3):
        """
        Call the API with a list of messages using OpenAI compatible format.
        Messages format: [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        """
        # DeepSeek specific: System message should be the first message in the list
        # The input messages are already in the correct format [{"role": "system", ...}, ...]
        
        # Retry logic with exponential backoff
        for attempt in range(max_retries):
            try:
                print(f"🤖 Calling API with {len(messages)} messages... (Attempt {attempt + 1}/{max_retries})")
                
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens or 4096,
                    stream=False
                )
                
                content = response.choices[0].message.content
                print(f"✅ API Call Successful (Response length: {len(content)} chars)")
                
                # Add delay between successful calls
                time.sleep(1)
                
                return content
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ API Call Failed (Attempt {attempt + 1}/{max_retries}): {error_msg}")
                
                # Check if it's a rate limit or quota error
                if "quota" in error_msg.lower() or "rate" in error_msg.lower() or "429" in error_msg:
                    if attempt < max_retries - 1:
                        # Exponential backoff: 2s, 4s, 8s
                        wait_time = 2 * (2 ** attempt)
                        print(f"⏳ Rate limit detected. Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                
                # If it's the last attempt or a different error, raise it
                if attempt == max_retries - 1:
                    raise e

ai_service = AIService()

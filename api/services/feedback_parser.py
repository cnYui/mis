import json
from .ai_service import ai_service

class FeedbackParser:
    async def parse(self, feedback_text, current_estimation={}):
        print(f"📝 [Feedback Parser] Parsing: {feedback_text}")
        
        module_info = self._extract_module_info(current_estimation)
        
        try:
            parsed = await self._parse_with_ai(feedback_text, module_info)
            
            # Calculate adjustment ratio
            if parsed.get('expectedEffort') and parsed.get('currentEffort'):
                parsed['adjustmentRatio'] = parsed['expectedEffort'] / parsed['currentEffort']
            elif parsed.get('expectedEffort') and not parsed.get('currentEffort'):
                # Try to find current effort from estimation
                current_val = self._find_module_effort(parsed.get('module'), current_estimation)
                if current_val:
                    parsed['currentEffort'] = current_val
                    parsed['adjustmentRatio'] = parsed['expectedEffort'] / current_val
            
            return parsed
        except Exception as e:
            print(f"❌ Feedback parsing failed: {str(e)}")
            # Fallback regex parsing could be added here
            raise e

    async def _parse_with_ai(self, feedback_text, module_info):
        system_prompt = """You are a feedback parser. Extract:
1. Module Name
2. Expected Effort (Person-Days)
3. Current Effort (Person-Days, if mentioned)

Output JSON:
{
  "module": "string",
  "expectedEffort": number,
  "currentEffort": number | null
}"""

        user_prompt = f"""Parse this feedback:
{feedback_text}

Context (Existing Modules):
{json.dumps(module_info, ensure_ascii=False)}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = ai_service.call_api_with_messages(messages, max_tokens=500)
        
        # Parse JSON
        import re
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group(0))
        raise ValueError("Could not parse JSON from AI response")

    def _extract_module_info(self, current_estimation):
        # Extract module info from markdown report
        # This is a simplified version
        return []

    def _find_module_effort(self, module_name, current_estimation):
        # Simplified lookup
        return None

feedback_parser = FeedbackParser()

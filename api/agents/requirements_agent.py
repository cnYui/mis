import os
import json
from ..services.ai_service import ai_service

class RequirementsAnalystAgent:
    def __init__(self):
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self):
        prompt_path = os.path.join(os.path.dirname(__file__), '../../requirements_analyst_prompt_无隐性需求.md')
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"❌ Failed to load system prompt: {str(e)}")
            return "You are a requirements analyst."

    async def execute(self, bidding_document, project_basic_info={}):
        print("📋 [Requirements Agent] Starting analysis...")
        
        user_prompt = self._build_user_prompt(bidding_document, project_basic_info)
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response_text = ai_service.call_api_with_messages(messages)
            result = self._parse_response(response_text)
            
            return {
                "success": True,
                "result": result,
                "raw_response": response_text
            }
        except Exception as e:
            print(f"❌ [Requirements Agent] Failed: {str(e)}")
            raise e

    def _build_user_prompt(self, bidding_document, project_basic_info):
        return f"""请基于以下招标书内容进行需求分析：

## 项目基本信息
- **项目名称**: {project_basic_info.get('project_name', '生产MIS系统')}
- **业务领域**: {project_basic_info.get('business_domain', '电力生产')}
- **项目规模**: {project_basic_info.get('scale', '大型')}

## 招标书内容

{bidding_document}

---

请按照提示词中的要求，完整分析上述招标书中的所有需求。

**输出要求**：
1. 必须识别所有明确描述的功能需求
2. 每个功能需求必须分解为具体的功能点（EI、EO、EQ、ILF、EIF）
3. 必须保留招标书的原文描述
4. 必须包含完整的function_points_preliminary数组，每个功能点包含：req_id, function_name, function_type, complexity, original_text, priority等字段

**输出格式**：
请以JSON格式输出结果，包含以下字段：
- report_markdown: 完整的Markdown格式需求分析报告
- function_points_preliminary: 功能点数组（必须包含所有识别的功能点）
- non_functional_requirements: 非功能性需求对象
- technical_constraints: 技术约束数组
- integration_requirements: 集成需求数组

请开始分析，并以JSON格式输出结果。"""

    def _parse_response(self, response_text):
        try:
            # Try to find JSON block
            import re
            json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response_text)
            if json_match:
                return json.loads(json_match.group(1))
            
            # Try parsing the whole text
            return json.loads(response_text)
        except Exception as e:
            print(f"⚠️ JSON parsing failed, returning raw text structure. Error: {str(e)}")
            return {
                "report_markdown": response_text,
                "function_points_preliminary": []
            }

requirements_agent = RequirementsAnalystAgent()

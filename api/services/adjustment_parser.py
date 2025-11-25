"""
参数提取服务
从用户的自然语言描述中提取调整参数
"""
from api.services.ai_service import ai_service
import json
import os


class AdjustmentParser:
    def __init__(self):
        self.prompt = self._load_prompt()
    
    def _load_prompt(self):
        """加载参数提取提示词"""
        prompt_path = os.path.join(
            os.path.dirname(__file__), 
            '../../adjustment_parser_prompt.md'
        )
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"❌ Failed to load adjustment parser prompt: {str(e)}")
            return ""
    
    async def parse(self, user_instruction, context=None):
        """
        解析用户的自然语言调整指令
        
        Args:
            user_instruction: 用户的自然语言描述
            context: 当前报告上下文（可选，用于更好的匹配）
        
        Returns:
            dict: 包含 adjustments 数组的字典
        """
        print(f"📝 [Adjustment Parser] 解析用户指令: {user_instruction}")
        
        # 构建用户消息
        user_message = f"""用户指令：{user_instruction}

请提取调整参数并返回 JSON 格式。"""
        
        messages = [
            {"role": "system", "content": self.prompt},
            {"role": "user", "content": user_message}
        ]
        
        try:
            # 调用 AI API
            response_text = ai_service.call_api_with_messages(messages)
            
            # 提取 JSON（移除可能的 markdown 代码块标记）
            response_text = response_text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            # 解析 JSON
            result = json.loads(response_text)
            
            print(f"✅ [Adjustment Parser] 成功提取 {len(result.get('adjustments', []))} 个调整")
            for adj in result.get('adjustments', []):
                print(f"   - {adj.get('action')}: {adj.get('target_name')} -> {adj.get('field')}={adj.get('value')}")
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"❌ [Adjustment Parser] JSON 解析失败: {str(e)}")
            print(f"   Response: {response_text[:200]}")
            return {
                "adjustments": [],
                "error": "参数提取失败，请提供更明确的指令"
            }
        except Exception as e:
            print(f"❌ [Adjustment Parser] 解析失败: {str(e)}")
            return {
                "adjustments": [],
                "error": str(e)
            }


# 创建全局实例
adjustment_parser = AdjustmentParser()

import os
import json
from ..services.ai_service import ai_service
from ..services.estimation_adjuster import estimation_adjuster

class EffortEstimationAgent:
    def __init__(self):
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self):
        prompt_path = os.path.join(os.path.dirname(__file__), '../../effort_estimation_agent_complete_修改.md')
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"❌ Failed to load system prompt: {str(e)}")
            return "You are an effort estimation expert."

    async def execute(self, requirements_report, adjustment_params=None):
        print("📊 [Effort Agent] Starting estimation...")
        
        user_prompt = self._build_user_prompt(requirements_report, adjustment_params)
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response_text = ai_service.call_api_with_messages(messages)
            result = self._parse_response(response_text)
            
            if adjustment_params:
                result['adjustment_info'] = {
                    "adjustmentRatio": adjustment_params.get('adjustmentRatio'),
                    "feedback": adjustment_params.get('feedback'),
                    "adjustedWeights": adjustment_params.get('weights'),
                    "adjustedProductivity": adjustment_params.get('productivity')
                }
            
            return {
                "success": True,
                "result": result,
                "raw_response": response_text
            }
        except Exception as e:
            print(f"❌ [Effort Agent] Failed: {str(e)}")
            raise e

    def _build_user_prompt(self, requirements_report, adjustment_params=None):
        function_points = requirements_report.get('function_points_preliminary', [])
        report_markdown = requirements_report.get('report_markdown', '')
        
        adjustment_instruction = ""
        if adjustment_params:
            adjustment_instruction = "\n\n" + estimation_adjuster.generate_adjustment_instruction(adjustment_params) + "\n\n"
            
        return f"""⚠️ **关键要求 - 必须严格遵守**：

**绝对禁止使用"待计算"、"待定"等占位符。所有数值必须使用实际计算结果。**

**计算顺序和强制要求**：

你必须按照以下顺序完成所有计算，每一步都不能跳过：

**第一步：功能点统计和计算**
1. 统计功能点清单，计算UFP、TCF、AFP
2. 计算功能点分析法工作量 = AFP ÷ 33.3（FP/人月）
3. 计算功能点分析法工期 = 工作量 ÷ 团队规模（如6-8人，取7人）

**第二步：COCOMO模型计算**
1. 估算代码行数 KLOC = AFP × 50 ÷ 1000（50 LOC/FP）
2. 选择项目类型系数（大型企业级系统使用半分离型：a=3.0, b=1.12, c=2.5, d=0.35）
3. 计算COCOMO工作量 = 3.0 × (KLOC)^1.12
4. 计算COCOMO工期 = 2.5 × (工作量)^0.35

**第三步：类比估算计算**
1. 使用历史数据平均效率 16.0 FP/人月
2. 计算类比估算工作量 = AFP ÷ 16.0
3. 估算类比估算工期 = 工作量 ÷ 7（假设7人团队）

**第四步：专家判断**
1. 基于项目规模、复杂度、团队经验等因素
2. 给出专家判断工作量（具体数值，如25人月）
3. 给出专家判断工期（具体数值，如8个月）

**第五步：三点估算**
1. 先完成加权平均（第六步）
2. 乐观估算 = 加权平均工作量 × 0.85（假设一切顺利）
3. 最可能估算 = 加权平均工作量（基于加权平均结果）
4. 悲观估算 = 加权平均工作量 × 1.3（考虑风险因素）
5. 期望值 = (乐观 + 4×最可能 + 悲观) / 6

**第六步：加权平均**
1. 使用上述所有方法的实际计算结果
2. 加权平均工作量 = 功能点法×0.4 + COCOMO×0.25 + 类比×0.2 + 专家×0.15
3. 加权平均工期 = 功能点法工期×0.4 + COCOMO工期×0.25 + 类比工期×0.2 + 专家工期×0.15

**第七步：最终估算结果（3.5）**
1. 综合加权平均和三点估算期望值
2. 考虑风险调整（如+20%）
3. 给出最终工作量、工期、置信度（如85%、90%）

**第八步：1.2 估算结果摘要**
1. 从3.5最终估算结果中提取总工作量
2. 从3.5最终估算结果中提取开发周期
3. 计算建议团队规模 = 总工作量(人月) ÷ 开发周期(月) ÷ 22（每月工作天数）≈ 具体人数
4. 从3.5最终估算结果中提取置信度

---

请基于以下需求分析结果进行工作量评估：

## 需求分析报告

{report_markdown}

## 功能点清单

{json.dumps(function_points, indent=2, ensure_ascii=False)}
{adjustment_instruction}
---

⚠️ **关键要求 - 必须严格遵守**：

**绝对禁止使用"待计算"、"待定"等占位符**。所有数值必须使用实际计算结果。

请按照提示词中的要求，基于上述需求分析结果进行完整的工作量评估。"""

    def _parse_response(self, response_text):
        try:
            import re
            json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response_text)
            if json_match:
                return json.loads(json_match.group(1))
            
            # Try to find JSON object if code block is missing
            json_match = re.search(r'\{[\s\S]*"total_effort"[\s\S]*\}', response_text)
            if json_match:
                return json.loads(json_match.group(0))
                
            return {
                "report_markdown": response_text,
                "total_effort": None
            }
        except Exception as e:
            print(f"⚠️ JSON parsing failed: {str(e)}")
            return {
                "report_markdown": response_text,
                "total_effort": None
            }

effort_agent = EffortEstimationAgent()

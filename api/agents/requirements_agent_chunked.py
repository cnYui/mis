import os
import json
import re
import asyncio
from ..services.ai_service import ai_service

class RequirementsAnalystAgentChunked:
    def __init__(self):
        self.prompt_part1 = self._load_prompt('requirements_analyst_prompt_part1.md')
        self.prompt_part2 = self._load_prompt('requirements_analyst_prompt_part2.md')
        self.prompt_part3 = self._load_prompt('requirements_analyst_prompt_part3.md')

    def _load_prompt(self, filename):
        prompt_path = os.path.join(os.path.dirname(__file__), '../../' + filename)
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"❌ Failed to load prompt {filename}: {str(e)}")
            return ""

    async def execute(self, bidding_document, project_basic_info={}, adjustments=None):
        print("📋 [Requirements Agent Chunked] Starting analysis...")
        
        if adjustments:
            print(f"📝 [Requirements Agent] 应用 {len(adjustments.get('adjustments', []))} 个用户调整")
        
        # Part 1: Sections 1-6
        print("📋 [Requirements Agent Chunked] Executing Part 1 (Sections 1-6)...")
        result_part1 = await self._execute_part(self.prompt_part1, bidding_document, project_basic_info, "Part 1", adjustments)
        
        # Part 2: Sections 7-9
        print("📋 [Requirements Agent Chunked] Executing Part 2 (Sections 7-9)...")
        result_part2 = await self._execute_part(self.prompt_part2, bidding_document, project_basic_info, "Part 2", adjustments)
        
        # Part 3: Section 10 (Appendix)
        print("📋 [Requirements Agent Chunked] Executing Part 3 (Section 10 - Appendix)...")
        result_part3 = await self._execute_part(self.prompt_part3, bidding_document, project_basic_info, "Part 3", adjustments)
        
        # Merge Results
        print("📋 [Requirements Agent Chunked] Merging results...")
        merged_result = self._merge_results(result_part1, result_part2, result_part3)
        
        return {
            "success": True,
            "result": merged_result
        }

    async def _execute_part(self, system_prompt, bidding_document, project_basic_info, part_name, adjustments=None):
        user_prompt = self._build_user_prompt(bidding_document, project_basic_info, part_name, adjustments)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response_text = ai_service.call_api_with_messages(messages)
            return self._parse_mixed_response(response_text)
        except Exception as e:
            print(f"❌ [Requirements Agent Chunked] {part_name} Failed: {str(e)}")
            # Return empty structure on failure
            return {"markdown": f"Error in {part_name}: {str(e)}", "json": {"function_points_preliminary": []}}

    def _build_user_prompt(self, bidding_document, project_basic_info, part_name, adjustments=None):
        # 构建调整指令部分
        adjustment_section = ""
        if adjustments and adjustments.get('adjustments'):
            adjustment_section = "\n\n## ⚠️ 用户强制调整指令 (User Overrides)\n\n"
            adjustment_section += "以下是用户明确指定的要求，必须无条件遵守：\n\n"
            
            for idx, adj in enumerate(adjustments['adjustments'], 1):
                target = adj.get('target_name', '')
                field = adj.get('field', '')
                value = adj.get('value', '')
                reason = adj.get('reason', '')
                
                if field == 'complexity':
                    field_text = "复杂度"
                elif field == 'function_type':
                    field_text = "功能类型"
                else:
                    field_text = field
                
                adjustment_section += f"{idx}. 功能点 \"{target}\" 必须标记为 **{field_text}: {value}**"
                if reason:
                    adjustment_section += f"（原因：{reason}）"
                adjustment_section += "\n"
            
            adjustment_section += "\n请在生成报告时严格执行上述约束，不要改变用户指定的属性值。\n"
        
        return f"""请基于以下招标书内容进行需求分析（{part_name}）：

## 项目基本信息
- **项目名称**: {project_basic_info.get('project_name', '生产MIS系统')}
- **业务领域**: {project_basic_info.get('business_domain', '电力生产')}
- **项目规模**: {project_basic_info.get('scale', '大型')}

## 招标书内容

{bidding_document}
{adjustment_section}
---

请按照提示词中的要求，完成{part_name}的分析工作。
请确保输出Markdown报告和JSON功能点清单。
"""

    def _parse_mixed_response(self, response_text):
        """
        Parse response that contains only Markdown text.
        No JSON extraction needed.
        """
        return {
            "markdown": response_text.strip()
        }

    def _merge_results(self, result1, result2, result3):
        # Merge Markdown from all three parts
        merged_markdown = (
            result1["markdown"] + "\n\n" + 
            result2["markdown"] + "\n\n" + 
            result3["markdown"]
        )
        
        # Construct final structure expected by the frontend and next agent
        return {
            "report_markdown": merged_markdown,
            "analysis_summary": "分3部分完成需求分析（1-6章、7-9章、10章附录）"
        }

requirements_agent = RequirementsAnalystAgentChunked()

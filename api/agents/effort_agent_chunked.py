import os
import asyncio
from ..services.ai_service import ai_service

class EffortEstimationAgentChunked:
    def __init__(self):
        self.prompt_part1 = self._load_prompt('effort_estimation_prompt_part1.md')
        self.prompt_part2 = self._load_prompt('effort_estimation_prompt_part2.md')
        self.prompt_part3 = self._load_prompt('effort_estimation_prompt_part3.md')

    def _load_prompt(self, filename):
        prompt_path = os.path.join(os.path.dirname(__file__), '../../' + filename)
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"❌ Failed to load prompt {filename}: {str(e)}")
            return ""

    async def execute(self, requirements_report):
        print("📊 [Effort Estimation Agent Chunked] Starting estimation...")
        
        # Part 1: Function Point Analysis (Chapters 1-2)
        print("📊 [Effort Estimation Agent Chunked] Executing Part 1 (Function Point Analysis)...")
        result_part1 = await self._execute_part(
            self.prompt_part1, 
            requirements_report, 
            "Part 1",
            None  # Part 1 doesn't need previous results
        )
        
        # Part 2: Estimation Methods and WBS (Chapters 3-8)
        print("📊 [Effort Estimation Agent Chunked] Executing Part 2 (Estimation Methods)...")
        result_part2 = await self._execute_part(
            self.prompt_part2,
            requirements_report,
            "Part 2",
            result_part1  # Part 2 needs Part 1 results
        )
        
        # Part 3: Analysis and Summary (Chapters 9-11)
        print("📊 [Effort Estimation Agent Chunked] Executing Part 3 (Analysis and Summary)...")
        result_part3 = await self._execute_part(
            self.prompt_part3,
            requirements_report,
            "Part 3",
            {"part1": result_part1, "part2": result_part2}  # Part 3 needs both results
        )
        
        # Merge Results
        print("📊 [Effort Estimation Agent Chunked] Merging results...")
        merged_result = self._merge_results(result_part1, result_part2, result_part3)
        
        return {
            "success": True,
            "result": merged_result
        }

    async def _execute_part(self, system_prompt, requirements_report, part_name, previous_results):
        user_prompt = self._build_user_prompt(requirements_report, part_name, previous_results)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response_text = ai_service.call_api_with_messages(messages)
            return response_text.strip()
        except Exception as e:
            print(f"❌ [Effort Estimation Agent Chunked] {part_name} Failed: {str(e)}")
            return f"Error in {part_name}: {str(e)}"

    def _build_user_prompt(self, requirements_report, part_name, previous_results):
        base_prompt = f"""## 需求分析报告

{requirements_report}

---

"""
        
        # If part_name is Part 2, include Part 1 results
        if part_name == "Part 2" and previous_results:
            base_prompt += f"""## Part 1 结果（功能点分析）

{previous_results}

---

"""
        
        # If part_name is Part 3, include both Part 1 and Part 2 results
        elif part_name == "Part 3" and previous_results:
            if "part1" in previous_results:
                base_prompt += f"""## Part 1 结果（功能点分析）

{previous_results['part1']}

---

## Part 2 结果（工作量估算）

{previous_results['part2']}

---

"""
        
        base_prompt += f"""请按照提示词要求，完成{part_name}的工作量评估工作。

**重要提醒**：
- 必须基于上述需求分析报告进行实际计算
- 禁止使用示例数据或占位符
- 必须完成所有计算步骤并展示完整过程
- 必须进行自我验证确保计算准确性
"""
        
        return base_prompt

    def _merge_results(self, result1, result2, result3):
        """
        智能合并三个部分的结果，确保章节顺序正确：
        1. 从 Part 3 提取第1章（估算概要）
        2. Part 1 的内容（第2章 功能点分析）
        3. Part 2 的内容（第3-8章）
        4. 从 Part 3 提取第9-11章（精度分析等）
        """
        import re
        
        # 提取第1章（估算概要）- 从 Part 3 中提取
        # 匹配 "## 1." 开头直到遇到下一个章节（## 2-9 或 ## 10-99）或文档结束
        chapter1_match = re.search(r'(##\s*1\..*?)(?=##\s*[2-9]\.|##\s*\d{2}\.|$)', result3, re.DOTALL)
        chapter1 = chapter1_match.group(1).strip() if chapter1_match else ""
        
        # 提取第9-11章（精度分析、总结、附录）- 从 Part 3 中提取
        # 匹配从 "## 9." 开始到文档结束的所有内容
        chapter9_onwards_match = re.search(r'(##\s*9\..*)', result3, re.DOTALL)
        chapter9_onwards = chapter9_onwards_match.group(1).strip() if chapter9_onwards_match else ""
        
        # 如果没有提取到第9章，说明 Part 3 只生成了第1章，那就用剩余内容
        if not chapter9_onwards:
            chapter9_onwards = result3
        
        # 按正确顺序组装：第1章 → 第2章 → 第3-8章 → 第9-11章
        parts = []
        if chapter1:
            parts.append(chapter1)
        if result1:
            parts.append(result1)
        if result2:
            parts.append(result2)
        if chapter9_onwards:
            parts.append(chapter9_onwards)
        
        merged_markdown = "\n\n".join(parts)
        
        # Construct final structure
        return {
            "report_markdown": merged_markdown,
            "estimation_summary": "分3部分完成工作量评估（功能点分析、工作量估算、分析总结）"
        }

effort_agent = EffortEstimationAgentChunked()

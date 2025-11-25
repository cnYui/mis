# 产品需求文档 (PRD)：需求分析人工调整与重生成功能

## 1. 背景与目标 (Background & Objectives)

### 1.1 背景
目前的智能评估系统能够基于招标书自动生成需求分析报告。然而，在实际应用中，AI 的初步分析可能无法完全覆盖用户的特定领域知识，或者用户对某些功能的复杂度、分类有不同的判断。目前缺乏一个直观、高效的机制让用户对分析结果进行微调。

### 1.2 目标
构建一个**基于自然语言的人工调整与重生成机制**。用户无需操作复杂的参数表格，只需通过自然语言描述修改意见，系统即可自动理解意图，提取结构化参数，并以此为约束条件重新生成分析报告，从而实现“人机协同”的精准评估。

## 2. 用户流程 (User Flow)

1.  **查看报告**：用户完成首次文档上传与分析，查看系统生成的《需求分析报告》。
2.  **提出修改**：在报告下方的“调整与优化”区域，用户在文本框中输入自然语言指令。
    *   *示例*：“将‘设备信息录入’功能的复杂度调整为‘复杂’，因为它涉及多表关联；另外增加一个‘数据导出’功能，属于EO类型。”
3.  **触发重生成**：用户点击“重新生成”按钮。
4.  **系统处理**：
    *   系统调用 AI 解析用户的自然语言，提取出具体的调整参数（如：修改复杂度、新增功能点）。
    *   系统锁定这些参数（Frozen Parameters）。
    *   系统基于原招标书 + 锁定参数，重新运行需求分析流程。
5.  **查看新报告**：系统展示更新后的报告，用户确认修改是否生效。

## 3. 功能需求 (Functional Requirements)

### 3.1 前端交互界面 (Frontend)

*   **位置**：在需求分析结果展示区域的底部。
*   **组件**：
    *   **标题**：🔧 调整与优化 (Refine & Optimize)
    *   **输入框**：多行文本域 (Textarea)，支持长文本输入。提供 Placeholder 提示用户输入格式（如：“请描述需要调整的内容，例如：将XX功能改为复杂...”）。
    *   **操作按钮**：
        *   “重新生成分析” (Re-generate Analysis)：点击后触发后端请求，按钮进入 Loading 状态。
    *   **反馈展示**：
        *   重生成过程中显示进度提示（如：“正在解析调整指令...”、“正在重新分析需求...”）。
        *   成功后自动刷新上方报告内容。

### 3.2 后端逻辑 (Backend)

#### 3.2.1 参数提取服务 (Parameter Extraction Service)
*   **输入**：用户的自然语言描述 + 当前的需求分析上下文（可选）。
*   **处理**：调用 Gemini API，使用专门的 Prompt 进行意图识别和参数提取。
*   **输出**：标准化的 JSON 结构（Adjustment Schema）。

**JSON 数据结构示例**：
```json
{
  "adjustments": [
    {
      "action": "modify", 
      "target_name": "设备信息录入", 
      "field": "complexity", 
      "value": "复杂",
      "reason": "用户指定涉及多表关联"
    },
    {
      "action": "add", 
      "target_name": "数据导出", 
      "function_type": "EO", 
      "complexity": "中等"
    }
  ]
}
```

#### 3.2.2 冻结参数处理 (Frozen Parameters Handling)
*   **机制**：在 Requirement Analyst Agent 中引入“冻结参数”逻辑。
*   **逻辑**：
    *   在生成功能点列表时，优先检查是否存在“冻结参数”。
    *   如果存在匹配的功能点（按名称匹配），强制使用冻结参数中的属性（类型、复杂度等），覆盖 AI 原本的判断。
    *   对于 `action: add` 的指令，强制在列表中追加新功能点。
    *   对于 `action: delete` 的指令，强制从列表中移除。

#### 3.2.3 重生成流程 (Re-generation Pipeline)
1.  接收用户文本。
2.  执行参数提取。
3.  加载原招标书文档。
4.  初始化 Requirement Analyst Agent，注入提取出的 `adjustments` 数据。
5.  执行 Part 1, Part 2, Part 3 分析（此时 Agent 会遵循冻结参数）。
6.  合并结果并返回。

## 4. 系统架构与接口 (Architecture & API)

### 4.1 新增 API 接口

*   `POST /api/refine-analysis`
    *   **Request Body**:
        ```json
        {
          "original_report_id": "...", // 或传递必要的上下文
          "user_instruction": "将设备录入改为复杂..."
        }
        ```
    *   **Response**:
        ```json
        {
          "success": true,
          "new_report": { ... }, // 完整的 Markdown 报告
          "extracted_adjustments": [ ... ] // 返回提取出的调整项，供前端展示确认（可选）
        }
        ```

### 4.2 Agent 交互图

```mermaid
sequenceDiagram
    User->>Frontend: 输入调整指令并点击重生成
    Frontend->>Backend: POST /api/refine-analysis
    Backend->>Gemini(Extractor): 提取参数(用户指令)
    Gemini(Extractor)-->>Backend: 返回 JSON Adjustments
    Backend->>Agent(Analyst): 执行分析(招标书, Adjustments)
    loop 每一部分分析 (Part 1-3)
        Agent(Analyst)->>Gemini(Analyst): 生成分析 (Prompt + Adjustments)
        Gemini(Analyst)-->>Agent(Analyst): 返回 Markdown (应用了调整)
    end
    Agent(Analyst)-->>Backend: 返回完整新报告
    Backend-->>Frontend: 返回新报告数据
    Frontend->>User: 更新展示
```

## 5. 提示词设计 (Prompt Design Strategy)

### 5.1 参数提取 Prompt
需要设计一个专门的 Prompt，指导 AI 从自然语言中提取：
*   **操作类型**：修改 (Modify)、新增 (Add)、删除 (Delete)。
*   **目标对象**：功能点名称。
*   **目标属性**：复杂度 (Complexity)、类型 (Type: EI/EO/EQ/ILF/EIF)。
*   **目标值**：简单/中等/复杂，或具体的类型值。

### 5.2 分析生成 Prompt (修改版)
需要在原有的 `requirements_analyst_prompt_partX.md` 中增加“用户调整指令”板块：
> **用户强制调整指令 (User Overrides)**：
> 以下是用户明确指定的要求，必须无条件通过：
> 1. 功能点 "设备信息录入" 必须标记为 **复杂**。
> 2. 必须包含功能点 "数据导出"，类型为 **EO**。
> ...请在生成报告时严格执行上述约束。

## 6. 风险与对策 (Risks & Mitigation)

*   **风险 1：AI 提取参数错误**。
    *   *对策*：在重生成前，可增加一个“确认步骤”，展示 AI 理解的调整内容（如：“我理解您想将A改为B，是否继续？”）。但在简化流程中，可以直接生成，若不对用户可再次调整。
*   **风险 2：功能点名称匹配失败**。
    *   *对策*：AI 在提取时可能无法精确匹配原报告中的名称。需要在 Prompt 中要求 AI 进行模糊匹配或语义匹配，或者在重生成时容忍一定的名称差异。
*   **风险 3：重生成耗时较长**。
    *   *对策*：前端显示清晰的进度条和状态提示，避免用户焦虑。

## 7. 后续扩展 (Future Scope)

*   **历史版本对比**：展示修改前后的差异对比 (Diff)。
*   **多轮对话微调**：支持聊天式的连续微调，而不仅是一次性指令。

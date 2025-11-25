# 生产MIS工作量评估系统

## 📋 项目简介

这是一个基于Kimi AI的智能工作量评估系统，使用两个Agent（需求分析 + 工作量评估）自动分析需求文档并生成工作量评估报告。

## ✨ 为什么使用JavaScript/Node.js？

**完全可以使用JS实现！** Node.js具有以下优势：

1. ✅ **全栈JavaScript** - 前后端统一语言，开发效率高
2. ✅ **丰富的生态系统** - npm有大量现成的库（express、multer、docx等）
3. ✅ **异步处理能力强** - 适合处理AI API调用等异步操作
4. ✅ **文件处理完善** - 支持Word文档读取（mammoth）和生成（docx）
5. ✅ **部署简单** - 无需Python环境，Node.js即可运行
6. ✅ **性能优秀** - V8引擎性能强大，足以处理文档转换和AI调用

**不需要Python！** 当前项目完全使用Node.js实现，包括：
- ✅ Word文档读取和转换
- ✅ AI API调用（Kimi）
- ✅ Word文档生成
- ✅ Web服务器和文件上传
- ✅ 前端界面

## 🚀 快速开始

### 1. 安装依赖

```bash
npm install
```

### 2. 配置环境变量

在项目根目录创建 `.env` 文件：

```env
AI_API_KEY=sk-your-kimi-api-key-here
AI_BASE_URL=https://api.moonshot.cn
AI_MODEL=moonshot-v1-128k
PORT=3000
```

### 3. 启动服务器

```bash
# 启动Web服务器（带前端界面）
npm start

# 或使用开发模式（自动重启）
npm run dev

# 或使用命令行模式（无前端）
npm run cli
```

### 4. 访问前端界面

打开浏览器访问：`http://localhost:3000`

## 📱 使用方式

### 方式1：Web界面（推荐）

1. 访问 `http://localhost:3000`
2. 填写项目信息（项目名称、业务领域、项目规模）
3. 上传Word需求文档（.doc 或 .docx）
4. 点击"开始评估"按钮
5. 等待评估完成（会显示进度）
6. 点击"下载评估报告"获取Word文档

### 方式2：命令行

```bash
npm run cli [文档路径]
```

默认使用 `生产MIS需求文档.docx`

## 🏗️ 项目结构

```
生产MIS/
├── public/                    # 前端静态文件
│   └── index.html            # Web界面
├── simplified-evaluation/     # 核心评估流程
│   ├── main.js               # 命令行入口
│   ├── requirements-analyst-agent.js    # 需求分析智能体
│   └── effort-estimation-agent.js      # 工作量评估智能体
├── src/
│   ├── server.js             # Express Web服务器
│   ├── services/
│   │   ├── ai-service.js     # Kimi API服务
│   │   └── document-converter.js  # Word文档转换
│   └── utils/
│       ├── date-helper.js    # 日期工具
│       └── word-generator.js # Word文档生成
├── requirements_analyst_prompt_无隐性需求.md    # 需求分析提示词
├── effort_estimation_agent_complete_修改.md    # 工作量评估提示词
└── package.json
```

## 🔧 技术栈

- **后端**: Node.js + Express
- **AI模型**: Kimi (moonshot-v1-128k)
- **文档处理**: 
  - `mammoth` - Word文档读取
  - `docx` - Word文档生成
- **文件上传**: `multer`
- **前端**: 原生HTML/CSS/JavaScript

## 📊 功能特性

- ✅ 支持Word文档上传（.doc, .docx）
- ✅ 实时进度显示
- ✅ 自动需求分析
- ✅ 自动工作量评估
- ✅ 生成Word格式评估报告
- ✅ 一键下载报告
- ✅ 美观的Web界面

## 📝 API接口

### POST /api/evaluate

上传文档并执行评估

**请求**:
- Content-Type: `multipart/form-data`
- 参数:
  - `document`: Word文档文件
  - `project_name`: 项目名称
  - `business_domain`: 业务领域
  - `scale`: 项目规模

**响应**:
```json
{
  "success": true,
  "message": "评估完成",
  "duration": "45.23",
  "data": {
    "requirements_report": {
      "function_points_count": 13
    },
    "effort_estimation": {
      "total_effort": "25.5 人月"
    }
  },
  "download": {
    "filename": "评估报告_2025-11-19T14-30-00.docx",
    "buffer": "base64编码的文档内容",
    "mimeType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
  }
}
```

### GET /api/health

健康检查

**响应**:
```json
{
  "status": "ok",
  "timestamp": "2025-11-19T14:30:00+08:00"
}
```

## 🎯 系统要求

- Node.js 14+
- npm 或 yarn
- Kimi API密钥

## 📖 详细文档

更多详细信息请查看：
- `simplified-evaluation/README.md` - 评估流程说明
- `simplified-evaluation/CODE_FILES_REFERENCE.md` - 代码文件参考

## 📝 许可证

MIT

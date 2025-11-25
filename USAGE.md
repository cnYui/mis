# 使用说明

## 🎯 回答您的问题

### Q: 为什么使用JS来写？

**A: JavaScript/Node.js完全可以实现所有功能！**

当前项目使用Node.js的原因：

1. **全栈统一** - 前后端都用JavaScript，开发效率高
2. **生态丰富** - npm有大量现成的库：
   - `express` - Web服务器
   - `multer` - 文件上传处理
   - `mammoth` - Word文档读取
   - `docx` - Word文档生成
   - `axios` - HTTP请求（调用Kimi API）
3. **性能优秀** - V8引擎性能强大，足以处理文档转换和AI调用
4. **部署简单** - 只需Node.js环境，无需Python

### Q: 是否必须使用Python？

**A: 不需要！** 当前项目完全使用Node.js实现：

- ✅ Word文档读取和转换（mammoth）
- ✅ AI API调用（axios调用Kimi API）
- ✅ Word文档生成（docx库）
- ✅ Web服务器和文件上传（express + multer）
- ✅ 前端界面（HTML/CSS/JavaScript）

## 🚀 快速开始

### 1. 启动服务器

```bash
npm start
```

### 2. 打开浏览器

访问：`http://localhost:3000`

### 3. 使用界面

1. 填写项目信息
2. 上传Word文档
3. 点击"开始评估"
4. 等待完成
5. 下载报告

## 📱 界面功能

### 上传文件
- 支持拖拽上传
- 支持点击选择
- 支持格式：.doc, .docx
- 最大文件：50MB

### 实时进度
- 步骤1：准备中
- 步骤2：需求分析中
- 步骤3：工作量评估中
- 步骤4：生成报告中

### 结果展示
- 功能点数量
- 总工作量（人月）
- 耗时统计
- 一键下载报告

## 🔧 技术实现

### 文件上传流程

```
用户上传文件
    ↓
Multer接收（内存存储）
    ↓
DocumentConverter转换Word为文本
    ↓
RequirementsAnalystAgent分析需求
    ↓
EffortEstimationAgent评估工作量
    ↓
WordGenerator生成Word文档
    ↓
返回Base64编码给前端
    ↓
前端自动下载
```

### 核心技术栈

| 功能 | 技术 | 说明 |
|------|------|------|
| Web服务器 | Express | 轻量级、高性能 |
| 文件上传 | Multer | 支持内存/磁盘存储 |
| Word读取 | Mammoth | 转换为Markdown/文本 |
| Word生成 | docx | 从Markdown生成Word |
| AI调用 | Axios | HTTP请求Kimi API |
| 前端 | 原生JS | 无需框架，轻量快速 |

## 💡 优势对比

### Node.js vs Python

| 特性 | Node.js | Python |
|------|---------|--------|
| 前后端统一 | ✅ 是 | ❌ 否 |
| 异步处理 | ✅ 原生支持 | ⚠️ 需要async/await |
| 文件处理 | ✅ 完善 | ✅ 完善 |
| Web框架 | ✅ Express | ✅ Flask/Django |
| 部署 | ✅ 简单 | ⚠️ 需要Python环境 |
| 性能 | ✅ 优秀 | ✅ 优秀 |

**结论：Node.js完全满足需求，无需Python！**

## 📝 注意事项

1. **环境变量** - 确保`.env`文件配置了Kimi API密钥
2. **文件大小** - 建议文档不超过50MB
3. **网络连接** - 需要能访问Kimi API
4. **浏览器** - 建议使用Chrome或Edge

## 🐛 常见问题

### Q: 上传文件后没有反应？
A: 检查浏览器控制台，查看是否有错误信息。确保API密钥配置正确。

### Q: 评估时间很长？
A: 正常现象。AI分析需要时间，通常需要30-120秒。

### Q: 生成的Word文档格式不对？
A: 当前使用简单的Markdown解析，复杂格式可能需要优化解析器。

### Q: 可以批量处理吗？
A: 当前版本不支持，可以后续添加批量处理功能。

## 🔄 后续优化

- [ ] 支持批量文件处理
- [ ] 优化Word文档格式（表格、图片等）
- [ ] 添加历史记录功能
- [ ] 支持更多文档格式（PDF、TXT等）
- [ ] 添加用户认证
- [ ] 优化Markdown解析器


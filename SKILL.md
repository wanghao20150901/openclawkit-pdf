---
name: pdf-toolkit
description: "PDF文件操作工具套件，提供PDF文件的浏览、内容提取、信息分析和基本处理功能。"
homepage: https://github.com/wanghao20150901/openclawkit-pdf.git
metadata: { "openclaw": { "emoji": "📄", "requires": { "bins": [], "python": ["pymupdf"] } } }
---

# PDF工具套件 (PDF Toolkit)

## 功能概述

这是一个功能完整的PDF文件操作工具套件，提供PDF文件的浏览、内容提取、信息分析和基本处理功能。

### 核心功能
- 📄 **PDF浏览**：查看PDF文档信息、页面内容
- 🔍 **内容提取**：提取文本、图像、表格内容
- 📊 **信息分析**：分析文档结构、统计信息
- 🛠️ **基本处理**：页面提取、合并、转换
- 🔒 **安全检查**：文档加密状态、权限检查

## 使用时机

✅ **使用此工具当：**
- 需要从PDF中提取文本内容
- 需要分析PDF文档结构和信息
- 需要批量处理多个PDF文件
- 需要检查PDF文档的安全性
- 需要进行PDF文档的基本操作

## 环境要求

- Python 3.6+
- 依赖包：
  - `pymupdf` (PyMuPDF) - PDF处理库

安装依赖：
```bash
pip install pymupdf
```

## 使用方法

### 命令行使用
```bash
# 查看帮助
python scripts/main.py --help

# 查看PDF信息
python scripts/main.py info --file document.pdf

# 提取PDF文本
python scripts/main.py extract --file document.pdf --output text.txt

# 分析PDF结构
python scripts/main.py analyze --file document.pdf

# 批量处理PDF
python scripts/main.py batch --input "*.pdf" --output output/
```

### Python API使用
```python
from openclawkit_pdf import PDFToolkit

# 初始化工具
pdf = PDFToolkit(debug=True)

# 打开PDF文件
doc_info = pdf.open_document('document.pdf')
print(f"文档信息: {doc_info}")

# 提取文本内容
text = pdf.extract_text(pages='1-5')
print(f"提取的文本: {text[:500]}...")

# 分析文档
analysis = pdf.analyze_document()
print(f"文档分析: {analysis}")

# 保存提取的内容
pdf.save_text('extracted_text.txt', text)
```

## 功能模块

### 1. 文档信息模块
- 获取文档元数据（作者、标题、主题等）
- 查看文档属性（页数、大小、加密状态）
- 检查文档完整性
- 识别扫描文档

### 2. 内容提取模块
- 文本提取（完整文本、按页面提取）
- 图像提取（保存页面为图像）
- 表格提取（识别和提取表格数据）
- 元数据提取（文档属性、书签）

### 3. 文档分析模块
- 页面结构分析
- 文本统计（字符数、词数、行数）
- 内容分类（文本、图像、表格比例）
- 语言检测

### 4. 基本处理模块
- 页面提取（提取特定页面）
- 页面合并（合并多个PDF）
- 格式转换（PDF转文本、图像）
- 文档拆分（按页面拆分）

### 5. 安全检查模块
- 加密状态检查
- 权限检查（打印、复制、编辑）
- 数字签名验证
- 恶意内容检测

## 示例代码

### 基础示例
```python
from openclawkit_pdf import PDFToolkit

# 创建工具实例
pdf = PDFToolkit()

# 打开PDF文档
if pdf.open_document('report.pdf'):
    # 获取文档信息
    info = pdf.get_document_info()
    print(f"文档标题: {info.title}")
    print(f"作者: {info.author}")
    print(f"页数: {info.page_count}")
    
    # 提取前3页文本
    text = pdf.extract_text(pages='1-3')
    print(f"提取的文本长度: {len(text)} 字符")
    
    # 分析文档
    stats = pdf.get_document_stats()
    print(f"平均每页字符数: {stats.avg_chars_per_page}")
    
    # 关闭文档
    pdf.close_document()
```

### 高级示例
```python
from openclawkit_pdf import PDFToolkit

pdf = PDFToolkit(debug=True)

# 批量处理PDF文件
pdf_files = ['report1.pdf', 'report2.pdf', 'report3.pdf']

for file in pdf_files:
    print(f"\n处理文件: {file}")
    
    if pdf.open_document(file):
        # 检查是否为扫描件
        if pdf.is_scanned_document():
            print("⚠️  这是扫描文档，可能需要OCR")
        else:
            # 提取和分析
            text = pdf.extract_text()
            analysis = pdf.analyze_content(text)
            
            # 生成报告
            report = pdf.generate_report(analysis)
            pdf.save_report(f"{file}_analysis.txt", report)
        
        pdf.close_document()
```

## 错误处理

工具包含完善的错误处理机制：
- 文件损坏或加密处理
- 内存不足处理
- 权限错误处理
- 格式不支持处理

## 性能优化

- **流式处理**：支持大文件分批处理
- **内存映射**：减少内存占用
- **并行提取**：多页面并行处理
- **缓存机制**：减少重复读取

## 更新日志

### v1.0.1 (2026-03-28)
- 初始版本发布
- 基础PDF浏览功能
- 文本提取功能
- 文档分析功能
- 基本处理功能

## 许可证

MIT License

## 作者

浩哥 (Hao Ge)

## 反馈与贡献

欢迎提交Issue和Pull Request：
- GitHub: https://github.com/wanghao20150901/openclawkit-pdf.git
- Email: 512975801@qq.com
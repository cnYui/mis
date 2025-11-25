"""
增强的 Markdown 转 Word 转换器
支持标题层级、表格、列表等格式
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re
import sys

def parse_markdown_table(lines, start_idx):
    """解析 Markdown 表格"""
    table_lines = []
    idx = start_idx
    
    # 收集所有表格行
    while idx < len(lines) and '|' in lines[idx]:
        table_lines.append(lines[idx])
        idx += 1
    
    if len(table_lines) < 2:
        return None, start_idx
    
    # 解析表头
    header_line = table_lines[0]
    headers = [cell.strip() for cell in header_line.split('|') if cell.strip()]
    
    # 跳过分隔线
    if len(table_lines) > 1:
        table_lines = table_lines[1:]  # 删除分隔线
        if table_lines and re.match(r'^\s*\|[\s\-:|]+\|\s*$', table_lines[0]):
            table_lines = table_lines[1:]
    
    # 解析数据行
    rows = []
    for line in table_lines:
        if re.match(r'^\s*\|[\s\-:|]+\|\s*$', line):  # 跳过分隔线
            continue
        cells = [cell.strip() for cell in line.split('|') if cell.strip()]
        if cells:
            rows.append(cells)
    
    return {'headers': headers, 'rows': rows}, idx

def add_table_to_doc(doc, table_data):
    """将表格数据添加到 Word 文档"""
    if not table_data or not table_data['headers']:
        return
    
    # 创建表格
    num_cols = len(table_data['headers'])
    num_rows = len(table_data['rows']) + 1  # +1 for header
    
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.style = 'Light Grid Accent 1'
    
    # 添加表头
    header_cells = table.rows[0].cells
    for idx, header in enumerate(table_data['headers']):
        if idx < len(header_cells):
            cell = header_cells[idx]
            cell.text = header
            # 表头加粗
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True
    
    # 添加数据行
    for row_idx, row_data in enumerate(table_data['rows']):
        if row_idx + 1 < len(table.rows):
            cells = table.rows[row_idx + 1].cells
            for col_idx, cell_data in enumerate(row_data):
                if col_idx < len(cells):
                    cells[col_idx].text = cell_data

def convert_markdown_to_word(markdown_file, output_file):
    """
    将 Markdown 文件转换为 Word 文档
    支持：标题（1-4级）、表格、列表、普通段落
    """
    print(f"📄 读取 Markdown 文件: {markdown_file}")
    
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    doc = Document()
    
    # 设置默认字体
    doc.styles['Normal'].font.name = '宋体'
    doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    doc.styles['Normal'].font.size = Pt(10.5)
    
    lines = content.split('\n')
    idx = 0
    
    print("📝 开始转换...")
    
    while idx < len(lines):
        line = lines[idx].rstrip()
        
        # 空行
        if not line:
            idx += 1
            continue
        
        # 检查是否是表格
        if '|' in line and idx + 1 < len(lines) and '|' in lines[idx + 1]:
            table_data, new_idx = parse_markdown_table(lines, idx)
            if table_data:
                add_table_to_doc(doc, table_data)
                idx = new_idx
                continue
        
        # 一级标题
        if line.startswith('# '):
            doc.add_heading(line[2:], level=1)
        # 二级标题
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        # 三级标题
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        # 四级标题
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
        # 无序列表
        elif line.startswith('- ') or line.startswith('* '):
            # 处理粗体标记
            text = line[2:]
            p = doc.add_paragraph(style='List Bullet')
            add_formatted_text(p, text)
        # 有序列表
        elif re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', line)
            p = doc.add_paragraph(style='List Number')
            add_formatted_text(p, text)
        # 普通段落
        else:
            # 移除代码块标记
            if line.startswith('```'):
                idx += 1
                continue
            
            p = doc.add_paragraph()
            add_formatted_text(p, line)
        
        idx += 1
    
    print(f"💾 保存 Word 文档: {output_file}")
    doc.save(output_file)
    print("✅ 转换完成!")

def add_formatted_text(paragraph, text):
    """添加带格式的文本（支持加粗）"""
    # 处理 **粗体** 标记
    parts = re.split(r'(\*\*.*?\*\*)', text)
    
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            # 粗体文本
            run = paragraph.add_run(part[2:-2])
            run.font.bold = True
        else:
            # 普通文本
            paragraph.add_run(part)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = 'generateFile.md'
    
    # 生成输出文件名
    output_file = input_file.replace('.md', '.docx')
    
    try:
        convert_markdown_to_word(input_file, output_file)
        print(f"\n🎉 成功生成 Word 文档: {output_file}")
    except Exception as e:
        print(f"\n❌ 转换失败: {str(e)}")
        import traceback
        traceback.print_exc()

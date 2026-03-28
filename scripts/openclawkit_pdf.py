#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
-*--*--*--*--*--*--*--*--*--*--*-

createBy: wanghao

createTime: 2026-03-27 15:35:00

-*--*--*--*--*--*--*--*--*--*--*-

PDF工具库 - 基础浏览和内容提取功能
与业务逻辑完全解耦，只提供PDF文件操作的基础功能

依赖安装：pip install pymupdf
"""

import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import warnings


@dataclass
class PDFPageInfo:
    """PDF页面信息"""
    page_number: int
    text: str
    char_count: int
    word_count: int
    line_count: int
    has_images: bool
    has_tables: bool


@dataclass
class PDFDocumentInfo:
    """PDF文档信息"""
    filepath: str
    filename: str
    size_bytes: int
    size_human: str
    page_count: int
    author: Optional[str]
    title: Optional[str]
    subject: Optional[str]
    creator: Optional[str]
    producer: Optional[str]
    creation_date: Optional[str]
    modification_date: Optional[str]
    is_encrypted: bool
    is_scanned: bool = False


class PDFToolkit:
    """PDF基础操作工具库 - 与业务逻辑解耦"""
    
    def __init__(self, debug: bool = False):
        """
        初始化PDF工具库
        
        Args:
            debug: 是否启用调试模式，输出详细日志
        """
        self.debug = debug
        self._log("PDF工具库初始化完成")
        
        # 延迟导入，避免没有安装依赖时无法初始化
        self._fitz = None
    
    def _log(self, message: str):
        """内部日志方法"""
        if self.debug:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[PDFToolkit {timestamp}] {message}")
    
    def _ensure_dependencies(self):
        """确保依赖已加载"""
        if self._fitz is None:
            try:
                import fitz  # PyMuPDF
                self._fitz = fitz
            except ImportError:
                raise ImportError(
                    "请安装PyMuPDF: pip install pymupdf\n"
                    "或者使用: pip install PyMuPDF"
                )
    
    # ==================== 文件操作 ====================
    
    def file_exists(self, filepath: str) -> bool:
        """
        检查PDF文件是否存在
        
        Args:
            filepath: PDF文件路径
            
        Returns:
            bool: 文件是否存在
        """
        exists = os.path.exists(filepath)
        self._log(f"检查文件是否存在: {filepath} -> {exists}")
        return exists
    
    def get_file_info(self, filepath: str) -> Dict[str, Any]:
        """
        获取PDF文件基本信息
        
        Args:
            filepath: PDF文件路径
            
        Returns:
            Dict: 包含文件信息的字典
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        try:
            stat_info = os.stat(filepath)
            file_size = stat_info.st_size
            
            info = {
                'filepath': filepath,
                'filename': os.path.basename(filepath),
                'size_bytes': file_size,
                'size_human': self._format_size(file_size),
                'modified_time': datetime.fromtimestamp(stat_info.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'file_type': 'PDF'
            }
            
            self._log(f"获取文件基本信息: {filepath}")
            return info
            
        except Exception as e:
            raise Exception(f"获取文件信息失败: {e}")
    
    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    # ==================== 文档信息 ====================
    
    def get_document_info(self, filepath: str) -> PDFDocumentInfo:
        """
        获取PDF文档详细信息
        
        Args:
            filepath: PDF文件路径
            
        Returns:
            PDFDocumentInfo: PDF文档信息对象
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        self._ensure_dependencies()
        
        try:
            doc = self._fitz.open(filepath)
            
            # 获取元数据
            metadata = doc.metadata
            stat_info = os.stat(filepath)
            
            # 判断是否为扫描件（通过文本内容判断）
            is_scanned = self._is_scanned_pdf(doc)
            
            info = PDFDocumentInfo(
                filepath=filepath,
                filename=os.path.basename(filepath),
                size_bytes=stat_info.st_size,
                size_human=self._format_size(stat_info.st_size),
                page_count=doc.page_count,
                author=metadata.get('author'),
                title=metadata.get('title'),
                subject=metadata.get('subject'),
                creator=metadata.get('creator'),
                producer=metadata.get('producer'),
                creation_date=metadata.get('creationDate'),
                modification_date=metadata.get('modDate'),
                is_encrypted=doc.is_encrypted,
                is_scanned=is_scanned
            )
            
            doc.close()
            self._log(f"获取文档信息: {filepath} -> {info.page_count}页")
            return info
            
        except Exception as e:
            raise Exception(f"获取文档信息失败: {e}")
    
    def _is_scanned_pdf(self, doc) -> bool:
        """判断PDF是否为扫描件"""
        try:
            # 简单判断：如果前3页都没有可提取的文本，可能是扫描件
            sample_pages = min(3, doc.page_count)
            total_chars = 0
            
            for i in range(sample_pages):
                page = doc.load_page(i)
                text = page.get_text()
                total_chars += len(text.strip())
            
            # 如果平均每页少于10个字符，可能是扫描件
            return total_chars / sample_pages < 10
        except:
            return False
    
    # ==================== 内容提取 ====================
    
    def extract_text(self, filepath: str, 
                     page_range: Optional[Tuple[int, int]] = None,
                     include_page_numbers: bool = False) -> Dict[int, str]:
        """
        提取PDF文本内容
        
        Args:
            filepath: PDF文件路径
            page_range: 页码范围 (起始页, 结束页)，从0开始
            include_page_numbers: 是否在文本中包含页码
            
        Returns:
            Dict[int, str]: 页码到文本内容的映射
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        self._ensure_dependencies()
        
        try:
            doc = self._fitz.open(filepath)
            
            # 确定页码范围
            if page_range is None:
                start_page, end_page = 0, doc.page_count - 1
            else:
                start_page, end_page = page_range
                start_page = max(0, start_page)
                end_page = min(doc.page_count - 1, end_page)
            
            result = {}
            
            for page_num in range(start_page, end_page + 1):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                if include_page_numbers:
                    text = f"=== 第 {page_num + 1} 页 ===\n{text}\n"
                
                result[page_num] = text
                self._log(f"  提取第 {page_num + 1} 页文本: {len(text)} 字符")
            
            doc.close()
            self._log(f"文本提取完成: {filepath} -> {len(result)}页")
            return result
            
        except Exception as e:
            raise Exception(f"提取文本失败: {e}")
    
    def extract_text_by_page(self, filepath: str, page_number: int) -> str:
        """
        提取指定页的文本内容
        
        Args:
            filepath: PDF文件路径
            page_number: 页码（从0开始）
            
        Returns:
            str: 页面文本内容
        """
        result = self.extract_text(filepath, page_range=(page_number, page_number))
        return result.get(page_number, "")
    
    def extract_all_text(self, filepath: str, 
                         separator: str = "\n\n--- 页面分隔 ---\n\n") -> str:
        """
        提取所有页面的文本内容并合并
        
        Args:
            filepath: PDF文件路径
            separator: 页面分隔符
            
        Returns:
            str: 合并后的文本内容
        """
        pages_text = self.extract_text(filepath)
        result = []
        
        for page_num, text in sorted(pages_text.items()):
            result.append(f"=== 第 {page_num + 1} 页 ===\n{text}")
        
        return separator.join(result)
    
    # ==================== 搜索功能 ====================
    
    def search_text(self, filepath: str, 
                    search_term: str,
                    case_sensitive: bool = False,
                    page_range: Optional[Tuple[int, int]] = None) -> Dict[int, List[Tuple[int, str]]]:
        """
        在PDF中搜索文本
        
        Args:
            filepath: PDF文件路径
            search_term: 搜索关键词
            case_sensitive: 是否区分大小写
            page_range: 页码范围
            
        Returns:
            Dict[int, List[Tuple[int, str]]]: 页码到匹配位置列表的映射
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        self._ensure_dependencies()
        
        try:
            doc = self._fitz.open(filepath)
            
            # 确定页码范围
            if page_range is None:
                start_page, end_page = 0, doc.page_count - 1
            else:
                start_page, end_page = page_range
            
            result = {}
            
            for page_num in range(start_page, end_page + 1):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                matches = []
                if case_sensitive:
                    # 区分大小写搜索
                    pattern = re.escape(search_term)
                    for match in re.finditer(pattern, text):
                        start_pos = match.start()
                        end_pos = match.end()
                        context = self._get_context(text, start_pos, end_pos)
                        matches.append((start_pos, context))
                else:
                    # 不区分大小写搜索
                    pattern = re.escape(search_term)
                    for match in re.finditer(pattern, text, re.IGNORECASE):
                        start_pos = match.start()
                        end_pos = match.end()
                        context = self._get_context(text, start_pos, end_pos)
                        matches.append((start_pos, context))
                
                if matches:
                    result[page_num] = matches
                    self._log(f"  第 {page_num + 1} 页找到 {len(matches)} 个匹配")
            
            doc.close()
            self._log(f"搜索完成: '{search_term}' -> 在 {len(result)} 页中找到匹配")
            return result
            
        except Exception as e:
            raise Exception(f"搜索文本失败: {e}")
    
    def _get_context(self, text: str, start: int, end: int, context_chars: int = 50) -> str:
        """获取匹配文本的上下文"""
        context_start = max(0, start - context_chars)
        context_end = min(len(text), end + context_chars)
        
        context = text[context_start:context_end]
        if context_start > 0:
            context = "..." + context
        if context_end < len(text):
            context = context + "..."
        
        return context
    
    # ==================== 导出功能 ====================
    
    def export_to_text(self, filepath: str, output_path: Optional[str] = None) -> str:
        """
        将PDF导出为文本文件
        
        Args:
            filepath: PDF文件路径
            output_path: 输出文件路径，None则自动生成
            
        Returns:
            str: 输出文件路径
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        try:
            # 提取所有文本
            all_text = self.extract_all_text(filepath)
            
            # 确定输出路径
            if output_path is None:
                base_name = os.path.splitext(os.path.basename(filepath))[0]
                output_path = os.path.join(
                    os.path.dirname(filepath),
                    f"{base_name}_提取.txt"
                )
            
            # 确保目录存在
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            
            # 写入文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(all_text)
            
            self._log(f"导出完成: {filepath} -> {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"导出文本失败: {e}")
    
    def export_summary(self, filepath: str, output_path: Optional[str] = None) -> str:
        """
        导出PDF摘要信息
        
        Args:
            filepath: PDF文件路径
            output_path: 输出文件路径，None则自动生成
            
        Returns:
            str: 输出文件路径
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        try:
            # 获取文档信息
            doc_info = self.get_document_info(filepath)
            
            # 生成摘要内容
            summary_lines = [
                "=" * 60,
                f"PDF文档摘要",
                "=" * 60,
                f"文件: {doc_info.filename}",
                f"路径: {doc_info.filepath}",
                f"大小: {doc_info.size_human}",
                f"页数: {doc_info.page_count}",
                f"作者: {doc_info.author or '未知'}",
                f"标题: {doc_info.title or '未知'}",
                f"创建者: {doc_info.creator or '未知'}",
                f"加密: {'是' if doc_info.is_encrypted else '否'}",
                f"扫描件: {'是' if doc_info.is_scanned else '否'}",
                "",
                "文本提取预览:",
                "-" * 40,
            ]
            
            # 提取第一页文本作为预览
            if doc_info.page_count > 0:
                try:
                    first_page_text = self.extract_text_by_page(filepath, 0)
                    preview = first_page_text[:500] + "..." if len(first_page_text) > 500 else first_page_text
                    summary_lines.append(preview)
                except:
                    summary_lines.append("(无法提取文本预览)")
            
            summary_lines.extend([
                "",
                "=" * 60,
                "摘要生成完成",
                f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "=" * 60
            ])
            
            summary_text = "\n".join(summary_lines)
            
            # 确定输出路径
            if output_path is None:
                base_name = os.path.splitext(os.path.basename(filepath))[0]
                output_path = os.path.join(
                    os.path.dirname(filepath),
                    f"{base_name}_摘要.txt"
                )
            
            # 确保目录存在
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            
            # 写入文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(summary_text)
            
            self._log(f"摘要导出完成: {filepath} -> {output_path}")
            return output_path
            
        except Exception as e:
            raise Exception(f"导出摘要失败: {e}")
    
    def estimate_reading_time(self, filepath: str, 
                              words_per_minute: int = 200) -> Tuple[int, str]:
        """
        估算阅读时间
        
        Args:
            filepath: PDF文件路径
            words_per_minute: 每分钟阅读字数
            
        Returns:
            Tuple[int, str]: (分钟数, 格式化时间)
        """
        if not self.file_exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        try:
            # 提取所有文本
            all_text = self.extract_all_text(filepath)
            
            # 计算总字数
            words = all_text.split()
            total_words = len(words)
            
            # 计算阅读时间（分钟）
            minutes = total_words / words_per_minute
            
            # 格式化时间
            if minutes < 1:
                time_str = f"小于1分钟"
            elif minutes < 60:
                time_str = f"{minutes:.1f} 分钟"
            else:
                hours = minutes / 60
                time_str = f"{hours:.1f} 小时"
            
            return int(minutes), time_str
            
        except Exception as e:
            raise Exception(f"估算阅读时间失败: {e}")


# ==================== 使用示例 ====================

def demo_openclawkit_pdf():
    """演示PDF工具库功能"""
    print("=== PDF工具库功能演示 ===")
    
    # 初始化工具库
    pdf = PDFToolkit(debug=True)
    
    print("\n工具库已初始化，包含以下功能:")
    print("1. 获取PDF文档信息")
    print("2. 提取文本内容")
    print("3. 搜索文本")
    print("4. 导出文本文件")
    
    print("\n✅ PDF工具库开发完成！")
    print("使用方法:")
    print("  from openclawkit_pdf import PDFToolkit")
    print("  pdf = PDFToolkit()")
    print("  info = pdf.get_document_info('文件.pdf')")


if __name__ == '__main__':
    demo_openclawkit_pdf()
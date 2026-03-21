# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 数据导出工具模块
"""
import csv
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


class DataExporter:
    """数据导出器，支持CSV、Excel、JSON、JSONL格式"""
    
    def __init__(self, output_dir: str = ".", output_format: str = "csv"):
        """
        初始化导出器
        
        Args:
            output_dir: 输出目录
            output_format: 输出格式 (csv/excel/json)
        """
        self.output_dir = Path(output_dir)
        self.output_format = output_format.lower()
        
        # 确保输出目录存在
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 临时目录（软件所在目录的temp文件夹）
        self.temp_dir = Path(__file__).parent.parent.parent.parent / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.base_filename = f"douyin_comments_{timestamp}"
        self.video_title = ""  # 视频标题
        
        # CSV表头
        self.headers = [
            "视频ID", "评论ID", "主评论ID", "是否作者回复", 
            "用户名", "评论内容", "精确时间", "地区", "点赞数"
        ]
        
        # 存储所有评论数据
        self.comments_data: List[Dict[str, Any]] = []
    
    def set_video_title(self, title: str):
        """设置视频标题并更新文件名
        
        Args:
            title: 视频标题
        """
        self.video_title = title
        
        # 清理标题中的非法字符
        if title:
            # 移除Windows文件名非法字符
            invalid_chars = '<>:"/\\|?*'
            clean_title = title
            for char in invalid_chars:
                clean_title = clean_title.replace(char, '')
            # 移除换行符和多余空格
            clean_title = clean_title.replace('\n', ' ').replace('\r', ' ')
            clean_title = ' '.join(clean_title.split())  # 合并多个空格
            # 限制长度（最多50个字符）
            clean_title = clean_title[:50]
            
            # 更新文件名：视频标题_时间戳
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.base_filename = f"{clean_title}_{timestamp}"
    
    def get_output_file(self) -> Path:
        """获取输出文件路径"""
        if self.output_format == "csv":
            return self.output_dir / f"{self.base_filename}.csv"
        elif self.output_format == "excel":
            return self.output_dir / f"{self.base_filename}.xlsx"
        elif self.output_format == "json":
            return self.output_dir / f"{self.base_filename}.json"
        elif self.output_format == "jsonl":
            return self.output_dir / f"{self.base_filename}.jsonl"
        else:
            return self.output_dir / f"{self.base_filename}.csv"
    
    def get_request_log_file(self) -> Path:
        """获取请求日志文件路径（临时目录）"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.temp_dir / f"douyin_request_log_{timestamp}.csv"
    
    def get_jsonl_file(self) -> Path:
        """获取JSONL文件路径（临时目录）"""
        return self.temp_dir / f"{self.base_filename}.jsonl"
    
    def create_jsonl_writer(self):
        """创建JSONL写入器（用于实时写入）
        
        Returns:
            tuple: (file_object, write_function)
        """
        jsonl_file = self.get_jsonl_file()
        f = open(jsonl_file, "w", encoding="utf-8")
        
        def write_comment(comment_data: List):
            """写入一条评论到JSONL文件
            
            Args:
                comment_data: [视频ID, 评论ID, 主评论ID, 是否作者回复, 用户名, 评论内容, 精确时间, 地区, 点赞数]
            """
            comment_dict = {
                "视频ID": comment_data[0],
                "评论ID": comment_data[1],
                "主评论ID": comment_data[2],
                "是否作者回复": comment_data[3],
                "用户名": comment_data[4],
                "评论内容": comment_data[5],
                "精确时间": comment_data[6],
                "地区": comment_data[7],
                "点赞数": comment_data[8]
            }
            f.write(json.dumps(comment_dict, ensure_ascii=False) + "\n")
            f.flush()  # 立即刷新到磁盘
        
        return f, write_comment
    
    def create_csv_writer(self):
        """创建CSV写入器（兼容原有代码）"""
        output_file = self.get_output_file()
        f = open(output_file, "w", newline="", encoding="utf-8-sig")
        writer = csv.writer(f)
        writer.writerow(self.headers)
        return f, writer
    
    def add_comment(self, comment_data: List):
        """
        添加一条评论数据
        
        Args:
            comment_data: 评论数据列表 [视频ID, 评论ID, 主评论ID, 是否作者回复, 用户名, 评论内容, 精确时间, 地区, 点赞数]
        """
        comment_dict = {
            "视频ID": comment_data[0],
            "评论ID": comment_data[1],
            "主评论ID": comment_data[2],
            "是否作者回复": comment_data[3],
            "用户名": comment_data[4],
            "评论内容": comment_data[5],
            "精确时间": comment_data[6],
            "地区": comment_data[7],
            "点赞数": comment_data[8]
        }
        self.comments_data.append(comment_dict)
    
    def export_to_csv(self) -> Path:
        """导出为CSV格式"""
        output_file = self.get_output_file()
        with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(self.headers)
            for comment in self.comments_data:
                writer.writerow([
                    comment["视频ID"], comment["评论ID"], comment["主评论ID"],
                    comment["是否作者回复"], comment["用户名"], comment["评论内容"],
                    comment["精确时间"], comment["地区"], comment["点赞数"]
                ])
        return output_file
    
    def export_to_excel(self) -> Path:
        """导出为Excel格式"""
        try:
            import openpyxl
        except ImportError:
            raise ImportError("需要安装 openpyxl 库才能导出Excel格式，请运行: pip install openpyxl")
        
        output_file = self.get_output_file()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "抖音评论"
        
        # 写入表头
        ws.append(self.headers)
        
        # 写入数据
        for comment in self.comments_data:
            ws.append([
                comment["视频ID"], comment["评论ID"], comment["主评论ID"],
                comment["是否作者回复"], comment["用户名"], comment["评论内容"],
                comment["精确时间"], comment["地区"], comment["点赞数"]
            ])
        
        # 调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # 最大宽度50
            ws.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(output_file)
        return output_file
    
    def export_to_json(self) -> Path:
        """导出为JSON格式"""
        output_file = self.get_output_file()
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(self.comments_data, f, ensure_ascii=False, indent=2)
        return output_file
    
    def export(self) -> Path:
        """根据配置的格式导出数据"""
        if not self.comments_data:
            return None
        
        if self.output_format == "csv":
            return self.export_to_csv()
        elif self.output_format == "excel":
            return self.export_to_excel()
        elif self.output_format == "json":
            return self.export_to_json()
        else:
            return self.export_to_csv()
    
    def get_comment_count(self) -> int:
        """获取评论总数"""
        return len(self.comments_data)
    
    def load_from_json(self, json_file: Path):
        """从JSON文件加载数据
        
        Args:
            json_file: JSON文件路径
        """
        with open(json_file, "r", encoding="utf-8") as f:
            self.comments_data = json.load(f)
    
    def load_from_jsonl(self, jsonl_file: Path):
        """从JSONL文件加载数据
        
        Args:
            jsonl_file: JSONL文件路径
        """
        self.comments_data = []
        with open(jsonl_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    self.comments_data.append(json.loads(line))

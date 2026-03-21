# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 极速模式收集器
通过拦截 XHR 请求直接获取接口数据
"""
import json
import threading
from collections import defaultdict
from datetime import datetime
from urllib.parse import urlparse, parse_qs

from ..utils.logger import log_print


class FastCollector:
    """极速模式：通过拦截 XHR 请求直接获取接口数据"""
    
    def __init__(self, request_log_writer=None, video_id=""):
        self.comments_data = []  # 存储解析出的评论
        self.lock = threading.Lock()
        self.request_count = defaultdict(int)  # 统计各接口调用次数
        self.request_log_writer = request_log_writer  # 请求日志写入器
        self.video_id = video_id  # 视频ID
        
    def set_video_id(self, video_id):
        """设置视频ID"""
        self.video_id = video_id
        
    def log_request(self, request_url, request_type, response_data):
        """记录请求日志
        
        Args:
            request_url: 完整请求URL
            request_type: 请求类型 (main/reply)
            response_data: 完整响应数据
        """
        if self.request_log_writer:
            try:
                # 将响应数据转为JSON字符串
                response_json = json.dumps(response_data, ensure_ascii=False)
                self.request_log_writer.writerow([
                    self.video_id,
                    request_type,
                    request_url,
                    response_json
                ])
            except Exception as e:
                print(f"  ⚠️ 记录请求日志失败: {e}")
        
    def parse_comment_from_api(self, comment_item, is_reply=False, parent_cid=""):
        """从 API 返回的 JSON 中解析单条评论
        
        接口数据结构：
        - cid: 评论ID
        - aweme_id: 视频ID
        - text: 评论内容
        - create_time: 创建时间戳
        - digg_count: 点赞数
        - ip_label: IP地区
        - user.nickname: 用户昵称
        - label_text: 标签文本（如"作者"）
        - reply_comment_total: 回复数量
        - root_comment_id: 子评论的根评论ID
        
        返回字段：
        - video_id: 视频ID
        - comment_id: 评论ID
        - parent_comment_id: 主评论ID (子评论时为所属主评论ID，主评论时为空)
        - is_author_reply: 是否为作者回复 (1=作者回复, 0=非作者回复)
        - user: 用户名
        - content: 评论内容
        - exact_time: 精确时间
        - location: 地区
        - likes: 点赞数
        """
        try:
            # 视频ID（优先使用评论中的aweme_id，其次使用collector中的video_id）
            aweme_id = comment_item.get("aweme_id", "") or self.video_id
            
            # 评论ID
            cid = comment_item.get("cid", "")
            
            # 用户名
            user = ""
            if "user" in comment_item and comment_item["user"]:
                user = comment_item["user"].get("nickname", "")
            
            # 评论内容
            content = comment_item.get("text", "")
            
            # 是否为作者回复 (label_type=1 表示作者)
            label_type = comment_item.get("label_type", -1)
            is_author_reply = 1 if label_type == 1 else 0
            
            # 不再在评论内容中添加"[作者]"前缀
            # 是否为作者回复已通过 is_author_reply 字段标识
            
            # 时间处理 - 只保留精确时间
            create_time = comment_item.get("create_time", 0)
            exact_time = ""
            
            if create_time:
                try:
                    dt = datetime.fromtimestamp(create_time)
                    exact_time = dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    exact_time = ""
            
            # 地区
            ip_label = comment_item.get("ip_label", "")
            
            # 点赞数（默认为0，不显示null）
            digg_count = comment_item.get("digg_count", 0) or 0
            likes = str(digg_count)
            
            # 主评论ID
            # 子评论时：使用 root_comment_id 或 parent_cid
            # 主评论时：为空
            parent_comment_id = ""
            if is_reply:
                # 优先使用 root_comment_id，其次使用传入的 parent_cid
                parent_comment_id = comment_item.get("root_comment_id", "") or parent_cid
            
            if content:
                return {
                    "video_id": aweme_id,
                    "comment_id": cid,
                    "parent_comment_id": parent_comment_id,
                    "is_author_reply": is_author_reply,
                    "user": user,
                    "content": content,
                    "exact_time": exact_time,
                    "location": ip_label,
                    "likes": likes
                }
        except Exception as e:
            log_print(f"⚠️ 解析评论失败: {e}")
        return None
    
    def handle_response(self, response):
        """处理响应，过滤评论接口"""
        try:
            url = response.url
            
            # 过滤目标接口
            if "/aweme/v1/web/comment/list/" in url and "/reply/" not in url:
                # 主评论接口
                self.request_count["main"] += 1
                self._parse_main_comments(response)
                
            elif "/aweme/v1/web/comment/list/reply/" in url:
                # 子评论（回复）接口
                self.request_count["reply"] += 1
                self._parse_reply_comments(response)
                
        except BaseException as e:
            # 捕获所有异常，包括 CancelledError
            pass
    
    def _parse_main_comments(self, response):
        """解析主评论接口
        
        接口: https://www-hj.douyin.com/aweme/v1/web/comment/list/
        数据结构: {"status_code": 0, "comments": [...]}
        """
        try:
            data = response.json()
        except BaseException as e:
            # 异步任务被取消或响应解析失败，静默忽略
            return
        
        try:
            request_url = response.url
            
            # 记录请求日志
            self.log_request(request_url, "main", data)
            
            # 检查状态码
            status_code = data.get("status_code", -1)
            if status_code != 0:
                print(f"  ⚠️ 主评论接口返回错误: status_code={status_code}")
                return
            
            comments = data.get("comments", [])
            
            if not comments:
                # 尝试其他字段
                comments = data.get("data", {}).get("comments", [])
            if not comments:
                comments = data.get("aweme_comments", [])
            
            # 从第一条评论中提取视频ID
            if comments and not self.video_id:
                self.video_id = comments[0].get("aweme_id", "")
            
            parsed_count = 0
            for item in comments:
                # 主评论：is_reply=False, parent_cid=""
                comment = self.parse_comment_from_api(item, is_reply=False, parent_cid="")
                if comment:
                    with self.lock:
                        self.comments_data.append(comment)
                    parsed_count += 1
            
            # 不再打印每条主评论的解析日志，由上层统一汇总
                    
        except Exception as e:
            log_print(f"⚠️ 解析主评论失败: {e}")
    
    def _parse_reply_comments(self, response):
        """解析子评论（回复）接口
        
        接口: https://www-hj.douyin.com/aweme/v1/web/comment/list/reply/
        数据结构: {"status_code": 0, "comments": [...]}
        
        子评论需要从 URL 或数据中获取所属的主评论ID
        """
        try:
            data = response.json()
        except BaseException as e:
            # 异步任务被取消或响应解析失败，静默忽略
            return
        
        try:
            request_url = response.url
            
            # 记录请求日志
            self.log_request(request_url, "reply", data)
            
            # 检查状态码
            status_code = data.get("status_code", -1)
            if status_code != 0:
                log_print(f"⚠️ 子评论接口返回错误: status_code={status_code}")
                return
            
            comments = data.get("comments", [])
            
            if not comments:
                # 尝试其他字段
                comments = data.get("data", {}).get("comments", [])
            if not comments:
                comments = data.get("reply_list", [])
            if not comments:
                comments = data.get("reply_comments", [])
            
            # 尝试从响应数据中获取主评论ID
            # 方式1：从响应根级别获取
            parent_cid = data.get("root_comment_id", "")
            if not parent_cid:
                parent_cid = data.get("reply_id", "")
            
            # 方式2：从URL参数中提取 comment_id（主评论ID）
            if not parent_cid:
                try:
                    parsed_url = urlparse(request_url)
                    query_params = parse_qs(parsed_url.query)
                    if "comment_id" in query_params:
                        parent_cid = query_params["comment_id"][0]
                except:
                    pass
            
            parsed_count = 0
            for item in comments:
                # 子评论：is_reply=True
                # parse_comment_from_api 会优先使用 item 中的 root_comment_id
                comment = self.parse_comment_from_api(item, is_reply=True, parent_cid=parent_cid)
                if comment:
                    with self.lock:
                        self.comments_data.append(comment)
                    parsed_count += 1
            
            # 不再打印每条子评论的解析日志，由上层统一汇总
                        
        except Exception as e:
            log_print(f"⚠️ 解析子评论失败: {e}")
    
    def get_and_clear_comments(self):
        """获取并清空当前收集的评论"""
        with self.lock:
            comments = self.comments_data.copy()
            self.comments_data.clear()
            return comments
    
    def get_stats(self):
        """获取统计信息"""
        with self.lock:
            return dict(self.request_count)

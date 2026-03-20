# -*- coding: utf-8 -*-
"""
抖音评论采集器 - 入口文件
"""
from scraper import scrape

if __name__ == "__main__":
    url = "https://v.douyin.com/RCcm3Kc-s6U/"  # ⚠️ 换成真实链接
    
    # 模式选择：
    # - "stable": 稳定模式，通过 DOM 解析提取评论
    # - "fast": 极速模式，通过拦截 XHR 请求直接获取接口数据
    scrape(url, mode="fast")

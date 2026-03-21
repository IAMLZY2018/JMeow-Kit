"""
工具函数模块
"""
from urllib.parse import parse_qs, urlparse


def get_val_from_url_by_query_key(url: str, query_key: str) -> str:
    """
    从URL的query参数中解析出query_key对应的值
    :param url: URL地址
    :param query_key: query参数的key
    :return: query参数的值
    """
    url_res = urlparse(url)
    url_query = parse_qs(url_res.query, keep_blank_values=True)

    try:
        query_val = url_query[query_key][0]
    except KeyError:
        raise KeyError(f"URL中不存在query参数: {query_key}")

    if len(query_val) == 0:
        raise ValueError(f"URL中query参数值长度为0: {query_key}")

    return url_query[query_key][0]

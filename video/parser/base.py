"""
视频解析器基类和数据结构定义
"""
import dataclasses
from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, List


class VideoSource(Enum):
    """
    视频来源枚举
    """
    DouYin = "douyin"  # 抖音 / 抖音火山版
    KuaiShou = "kuaishou"  # 快手
    PiPiXia = "pipixia"  # 皮皮虾
    WeiBo = "weibo"  # 微博
    WeiShi = "weishi"  # 微视
    LvZhou = "lvzhou"  # 绿洲
    ZuiYou = "zuiyou"  # 最右
    QuanMin = "quanmin"  # 度小视(原 全民小视频)
    XiGua = "xigua"  # 西瓜
    LiShiPin = "lishipin"  # 梨视频
    PiPiGaoXiao = "pipigaoxiao"  # 皮皮搞笑
    HuYa = "huya"  # 虎牙
    AcFun = "acfun"  # A站
    DouPai = "doupai"  # 逗拍
    MeiPai = "meipai"  # 美拍
    QuanMinKGe = "quanminkge"  # 全民K歌
    SixRoom = "sixroom"  # 六间房
    XinPianChang = "xinpianchang"  # 新片场
    HaoKan = "haokan"  # 好看视频
    BiliBili = "bilibili"  # 哔哩哔哩
    RedBook = "redbook"  # 小红书
    Twitter = "twitter"  # Twitter/X


@dataclasses.dataclass
class VideoAuthor:
    """
    视频作者信息
    """
    uid: str = ""  # 作者ID
    name: str = ""  # 作者昵称
    avatar: str = ""  # 作者头像


@dataclasses.dataclass
class ImgInfo:
    """
    图集图片信息
    """
    url: str = ""  # 图片URL
    live_photo_url: str = ""  # LivePhoto视频地址


@dataclasses.dataclass
class VideoInfo:
    """
    视频信息
    """
    video_url: str  # 视频播放地址
    cover_url: str  # 视频封面地址
    title: str = ""  # 视频标题
    music_url: str = ""  # 音乐播放地址
    images: List[ImgInfo] = dataclasses.field(default_factory=list)  # 图集图片列表
    author: VideoAuthor = dataclasses.field(default_factory=VideoAuthor)  # 作者信息


class BaseParser(ABC):
    """
    视频解析器基类
    """

    # 移动端User-Agent
    MOBILE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1"

    @staticmethod
    def get_default_headers() -> Dict[str, str]:
        """
        获取默认请求头
        """
        return {
            "User-Agent": BaseParser.MOBILE_UA,
        }

    @abstractmethod
    async def parse_share_url(self, share_url: str) -> VideoInfo:
        """
        解析分享链接，获取视频信息
        :param share_url: 视频分享链接
        :return: VideoInfo
        """
        pass

    @abstractmethod
    async def parse_video_id(self, video_id: str) -> VideoInfo:
        """
        解析视频ID，获取视频信息
        :param video_id: 视频ID
        :return: VideoInfo
        """
        pass

"""
数据模型
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class VideoResult:
    """视频结果数据类"""
    title: str
    bvid: str
    author: str
    play: int
    duration: str
    description: str
    url: str
    pubdate: str
    aid: Optional[str] = None

    def to_dict(self):
        return {
            'title': self.title,
            'bvid': self.bvid,
            'aid': self.aid or '',
            'author': self.author,
            'play': self.play,
            'duration': self.duration,
            'description': self.description,
            'url': self.url,
            'pubdate': self.pubdate
        }

    def __repr__(self):
        return f"<Video: {self.title[:20]}...>"
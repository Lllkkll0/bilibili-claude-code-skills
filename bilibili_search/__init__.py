"""
Bilibili Search Tool - 稳定的B站视频搜索工具
"""

from .core import BilibiliSearch
from .models import VideoResult

__version__ = "1.0.0"
__author__ = "Your Name"
__license__ = "MIT"

__all__ = ["BilibiliSearch", "VideoResult"]
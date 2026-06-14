import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
FRONTEND_DIR = BASE_DIR / "frontend"

DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")
QWEN_VL_MODEL = "qwen-vl-max"

HOST = "0.0.0.0"
PORT = 8000

GRADES = ["一年级", "二年级", "三年级", "四年级", "五年级",
          "六年级", "七年级", "八年级", "九年级",
          "高一", "高二", "高三"]
SUBJECTS = ["数学", "语文", "英语", "物理", "化学", "生物", "历史", "地理", "政治"]

MAX_IMAGE_SIZE = 20 * 1024 * 1024

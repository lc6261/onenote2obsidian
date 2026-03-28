# -*- coding: utf-8 -*-
"""
配置文件 - OneNote 转 Obsidian
"""
import os

# 输入
ONEPKG_FILE = r"F:\mynote\ashesoftime.onepkg"
EXTRACTED_DIR = r"F:\mynote\ashesoftime_extracted"

# 输出
OUTPUT_DIR = r"F:\mynote\ashesoftime_obsidian"

# 图片输出目录（在 OUTPUT_DIR 下）
IMG_DIR = os.path.join(OUTPUT_DIR, "images")

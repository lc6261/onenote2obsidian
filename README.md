# onenote2obsidian

OneNote (.onepkg → .one) 转 Obsidian Vault 的 Python 工具。

## 功能

1. **转换** — 解析 OneNote .one 文件，生成 Markdown（保留文本顺序、图片位置、附件）
2. **清理** — HYPERLINK 标签、图片路径修复、内联显示、问题文件名重命名
3. **一键流程** — 转换 + 清理一步到位

## 依赖

```bash
pip install aspose-note cabfile
```

## 使用

### 一键全流程
```bash
python full_pipeline.py
```

### 分步执行
```bash
# 1. 解压 .onepkg（只需一次）
python convert.py --extract

# 2. 转换 .one → .md（含图片+附件）
python convert.py

# 3. 清理内容
python cleanup.py
```

## 配置

编辑 `config.py` 修改路径：
- `ONEPKG_FILE` — 输入的 .onepkg 文件
- `EXTRACTED_DIR` — 解压后的 .one 文件目录
- `OUTPUT_DIR` — Obsidian Vault 输出目录

## 转换特性

- ✅ 保留笔记本/分区层级（每个 .one → 一个文件夹）
- ✅ 页面标题 → Markdown 标题
- ✅ 图片在文章中的原始位置（内联显示 `![[images/...]]`）
- ✅ 附件在原文位置提取并引用
- ✅ 中文编码正确
- ✅ `[[]]` 双向链接完整保留

## 清理特性

- 清理 HYPERLINK 标签（保留显示文本）
- 修复图片相对路径 → vault 根绝对路径
- 确保图片链接 `![[images/]]` 内联显示
- 重命名 HYPERLINK/untitled 问题文件名
- 删除空文件夹

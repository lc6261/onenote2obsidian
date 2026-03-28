# -*- coding: utf-8 -*-
"""
OneNote .one → Obsidian Markdown 转换器

功能：
- 每个 .one 分区文件 → 一个文件夹
- 页面标题 → Markdown 标题
- 图片在原文位置内联显示 (![[images/...]])
- 附件在原文位置提取并引用
- 双向链接 [[]] 完整保留

用法：
  python convert.py              # 转换 .one → .md
  python convert.py --extract    # 先解压 .onepkg
"""
from aspose.note import Document, Page, Image, AttachedFile
import os, re, unicodedata, sys, argparse
import cabfile

sys.setrecursionlimit(10000)

from config import ONEPKG_FILE, EXTRACTED_DIR, OUTPUT_DIR, IMG_DIR


def safe_fn(name):
    """文件名安全化"""
    safe = re.sub(r'[<>:"/\\|?*\r\n\t]', "_", str(name))
    safe = "".join(c for c in safe if unicodedata.category(c) not in ("Cc", "Cs"))
    return safe[:50].strip() or "untitled"


def collect_nodes(node, collected, visited, max_d=50, d=0):
    """递归收集节点"""
    if d > max_d or id(node) in visited:
        return
    visited.add(id(node))
    collected.append(node)
    try:
        for child in node.GetChildNodes(object):
            collect_nodes(child, collected, visited, max_d, d + 1)
    except:
        pass


def page_content(page, out_dir, img_dir, rel_path, base_safe, safe_title):
    """生成页面内容（文本 + 图片 + 附件，保持原始顺序）"""
    nodes = []
    collect_nodes(page, nodes, set())

    lines = []
    img_idx = 0

    for n in nodes:
        if isinstance(n, Image) and n.Bytes and len(n.Bytes) > 0:
            # 确定图片格式
            ext = "png"
            if len(n.Bytes) > 4:
                if n.Bytes[:4] == b"\xff\xd8\xff\xe0":
                    ext = "jpg"
                elif n.Bytes[:4] == b"GIF8":
                    ext = "gif"

            # 保存图片
            img_subdir = os.path.join(
                img_dir, rel_path if rel_path != "." else "", base_safe, safe_title
            )
            os.makedirs(img_subdir, exist_ok=True)
            img_name = f"img_{img_idx + 1:03d}.{ext}"
            img_full = os.path.join(img_subdir, img_name)

            with open(img_full, "wb") as imgf:
                imgf.write(n.Bytes)

            # 计算从 out_dir 的相对路径
            rel = os.path.relpath(img_full, out_dir).replace("\\", "/")
            lines.append(f"\n![[{rel}]]\n")
            img_idx += 1

        elif hasattr(n, "Text") and n.Text:
            text = n.Text.strip()
            if text and len(text) > 1:
                lines.append(text)

        elif isinstance(n, AttachedFile) and n.FileName:
            # 保存附件到笔记所在文件夹
            safe_name = safe_fn(str(n.FileName))
            att_path = os.path.join(out_dir, safe_name)
            if n.Bytes and len(n.Bytes) > 0 and not os.path.exists(att_path):
                os.makedirs(out_dir, exist_ok=True)
                with open(att_path, "wb") as afh:
                    afh.write(n.Bytes)
            lines.append(f"\n📎 **附件:** [[{safe_name}]]\n")

    return "\n\n".join(lines)


def extract_onepkg():
    """解压 .onepkg 文件"""
    print(f"解压 {ONEPKG_FILE} → {EXTRACTED_DIR}")
    os.makedirs(EXTRACTED_DIR, exist_ok=True)
    with cabfile.CabFile(ONEPKG_FILE) as cf:
        cf.extractall(EXTRACTED_DIR)

    one_count = sum(1 for r, d, fs in os.walk(EXTRACTED_DIR) for f in fs if f.endswith('.one'))
    print(f"解压完成: {one_count} 个 .one 文件")


def convert():
    """转换 .one 文件为 Markdown"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)

    total_files = total_pages = errors = 0

    for root, dirs, files in os.walk(EXTRACTED_DIR):
        for f in files:
            if not f.endswith(".one"):
                continue

            one_path = os.path.join(root, f)
            rel_path = os.path.relpath(root, EXTRACTED_DIR)
            base_safe = safe_fn(os.path.splitext(f)[0])
            out_dir = os.path.join(OUTPUT_DIR, rel_path, base_safe) if rel_path != "." else os.path.join(OUTPUT_DIR, base_safe)
            os.makedirs(out_dir, exist_ok=True)

            try:
                doc = Document(one_path)
                pages = doc.GetChildNodes(Page)

                for pi, page in enumerate(pages):
                    # 获取页面标题
                    title = "untitled"
                    try:
                        if (hasattr(page, 'Title') and page.Title
                                and hasattr(page.Title, 'TitleText') and page.Title.TitleText):
                            title = page.Title.TitleText.Text.strip()
                    except:
                        pass

                    content = page_content(
                        page, out_dir, IMG_DIR, rel_path, base_safe, safe_fn(title)
                    )
                    if not content.strip():
                        content = "(无文本内容)"

                    safe_title = safe_fn(title)
                    fn = f"{safe_title}.md"
                    if os.path.exists(os.path.join(out_dir, fn)):
                        fn = f"{safe_title}_{pi + 1}.md"

                    md_path = os.path.join(out_dir, fn)
                    with open(md_path, "w", encoding="utf-8") as mf:
                        mf.write(f"# {title}\n\n{content}\n")

                    total_pages += 1
                total_files += 1
                print(f"  ✅ {rel_path}/{f} → {total_pages} 页")
            except Exception as e:
                errors += 1
                print(f"  ❌ {f}: {e}")

    print(f"\n完成! {total_files} 文件 → {total_pages} 页 Markdown, 失败 {errors}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='OneNote → Obsidian 转换器')
    parser.add_argument('--extract', action='store_true', help='先解压 .onepkg')
    args = parser.parse_args()

    if args.extract:
        extract_onepkg()
    else:
        convert()

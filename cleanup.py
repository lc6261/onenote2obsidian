# -*- coding: utf-8 -*-
"""
Obsidian Vault 清理脚本

功能：
- 清理 OneNote 转换产生的 HYPERLINK 标签（保留显示文本）
- 修复图片相对路径 → vault 根绝对路径
- 确保图片链接内联显示 (![[images/...]])
- 重命名 HYPERLINK/untitled 问题文件名
- 删除空文件夹
- 最终验证

用法：
  python cleanup.py
"""
import os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

from config import OUTPUT_DIR

BASE = OUTPUT_DIR


def clean_file_contents():
    """清理文件内容"""
    print("=" * 50)
    print("PART 1: 清理文件内容")
    print("=" * 50)

    hl_cleaned = [0]
    img_path_fixed = [0]
    img_bang_fixed = [0]
    files_modified = [0]

    for root, dirs, files in os.walk(BASE):
        skip = ['.obsidian', '__pycache__']
        if any(s in root for s in skip):
            continue
        for f in files:
            if not f.endswith('.md'):
                continue
            fp = os.path.join(root, f)
            try:
                with open(fp, 'r', encoding='utf-8') as fh:
                    content = fh.read()
            except:
                continue

            original = content

            # 清理 HYPERLINK 标签（保留显示文本）
            hl_count = len(re.findall(r'HYPERLINK', content))
            if hl_count > 0:
                content = re.sub(r'HYPERLINK\s+"[^"]*"', '', content)
                content = content.replace('\ufdfb', '')
                hl_cleaned[0] += hl_count

            # 修复图片路径：../images/xxx → images/xxx（逐行，行末匹配，支持文件名含 ]）
            new_lines = []
            for line in content.split('\n'):
                def fix_img_path(m):
                    inner = m.group(2)
                    new_inner = re.sub(r'^(\.\./)+', '', inner)
                    if new_inner == inner:
                        return m.group(0)
                    img_path_fixed[0] += 1
                    prefix = m.group(1)
                    return prefix + '[[' + new_inner + ']]'
                line = re.sub(r'(!?)\[\[(\.\./.+)\]\]\s*$', fix_img_path, line)
                new_lines.append(line)
            content = '\n'.join(new_lines)

            # 确保图片链接有 ! 前缀（内联显示）
            def add_bang(m):
                img_bang_fixed[0] += 1
                return '!' + m.group(0)
            content = re.sub(
                r'(?<!!)\[\[images/[^\]]+\.(?:png|jpg|gif|webp|bmp)\]\]',
                add_bang, content, flags=re.IGNORECASE
            )

            # 清理多余空行
            content = re.sub(r'\n{3,}', '\n\n', content).strip()

            if content != original:
                with open(fp, 'w', encoding='utf-8') as fh:
                    fh.write(content)
                files_modified[0] += 1

    print(f"  清理 HYPERLINK: {hl_cleaned[0]}")
    print(f"  修复图片路径: {img_path_fixed[0]}")
    print(f"  修复图片内联(!): {img_bang_fixed[0]}")
    print(f"  修改文件: {files_modified[0]}")


def fix_problem_filenames():
    """处理问题文件名（HYPERLINK、untitled）"""
    print("\n" + "=" * 50)
    print("PART 2: 处理问题文件名")
    print("=" * 50)

    def read_title(fp):
        try:
            with open(fp, 'r', encoding='utf-8') as fh:
                content = fh.read(1000)
        except:
            return None
        content = re.sub(r'HYPERLINK\s+"[^"]*"', '', content)
        content = content.replace('\ufdfb', '')
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        for line in lines:
            if re.match(r'^#?\d{4}年', line):
                continue
            if line.startswith('#'):
                line = line.lstrip('#').strip()
            if len(line) > 3 and not line.startswith('Related'):
                return line[:80]
        return None

    def is_empty_note(fp):
        try:
            with open(fp, 'r', encoding='utf-8') as fh:
                content = fh.read()
        except:
            return True
        content = re.sub(r'HYPERLINK\s+"[^"]*"', '', content)
        content = content.replace('\ufdfb', '')
        content = re.sub(r'##\s*Related\s*Notes.*', '', content, flags=re.DOTALL)
        content = re.sub(r'#?\d{4}年.*?---', '', content, flags=re.DOTALL)
        return len(content.strip()) < 20

    renamed = [0]
    deleted = [0]

    for root, dirs, files in os.walk(BASE):
        skip = ['.obsidian', '__pycache__', 'images']
        if any(s in root for s in skip):
            continue
        for f in list(files):
            if not f.endswith('.md'):
                continue
            fp = os.path.join(root, f)
            is_hl = 'HYPERLINK' in f or (f.startswith('https') and '_' in f)
            is_ut = 'untitled' in f.lower()

            if not is_hl and not is_ut:
                continue

            if is_empty_note(fp):
                os.remove(fp)
                deleted[0] += 1
                print(f"  DEL: {os.path.relpath(fp, BASE)[:60]}")
                continue

            title = read_title(fp)
            if not title:
                continue

            safe = re.sub(r'[\\/:*?"<>|]', '_', title).strip()
            safe = safe.replace('\ufdfb', '')
            dst = os.path.join(root, safe + '.md')
            if not os.path.exists(dst):
                shutil.move(fp, dst)
                renamed[0] += 1
                print(f"  RENAME: {f[:40]}... -> {safe}.md")

    print(f"  重命名: {renamed[0]}")
    print(f"  删除空文件: {deleted[0]}")


def delete_empty_folders():
    """删除空文件夹"""
    print("\n" + "=" * 50)
    print("PART 3: 删除空文件夹")
    print("=" * 50)

    deleted = [0]
    for _ in range(5):
        for root, dirs, files in os.walk(BASE, topdown=False):
            skip = ['.obsidian', '__pycache__', 'images']
            if any(s in root for s in skip):
                continue
            sub_dirs = [d for d in dirs if d not in skip]
            md_files = [f for f in files if f.endswith('.md')]
            if not sub_dirs and not md_files:
                try:
                    os.rmdir(root)
                    deleted[0] += 1
                except:
                    pass

    print(f"  删除: {deleted[0]}")


def final_verify():
    """最终验证"""
    print("\n" + "=" * 50)
    print("最终验证")
    print("=" * 50)

    total_md = 0
    bad_names = 0
    total_links = 0
    img_links = 0
    img_bang = 0
    bad_brackets = 0

    for root, dirs, files in os.walk(BASE):
        skip = ['.obsidian', '__pycache__', 'images']
        if any(s in root for s in skip):
            continue
        for f in files:
            if f.endswith('.md'):
                total_md += 1
                if 'HYPERLINK' in f or 'untitled' in f.lower():
                    bad_names += 1
                fp = os.path.join(root, f)
                try:
                    with open(fp, 'r', encoding='utf-8') as fh:
                        c = fh.read()
                    links = re.findall(r'\[\[([^\]|]+)', c)
                    total_links += len(links)
                    img_links += len(re.findall(r'\[\[images/', c))
                    img_bang += len(re.findall(r'!\[\[images/', c))
                    if ']]]]' in c:
                        bad_brackets += 1
                except:
                    pass

    print(f"总 .md 文件: {total_md}")
    print(f"总链接: {total_links}")
    print(f"图片链接: {img_links} (内联 ![[: {img_bang})")
    print(f"问题文件名: {bad_names}")
    print(f"多余 ]]]: {bad_brackets}")

    if bad_names == 0 and bad_brackets == 0 and img_bang == img_links:
        print("\n✅ ALL CLEAN!")
    else:
        print(f"\n⚠️ 有问题需要处理")


if __name__ == '__main__':
    import datetime
    print("Obsidian Vault 清理")
    print(f"路径: {BASE}")
    print(f"时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    clean_file_contents()
    fix_problem_filenames()
    delete_empty_folders()
    final_verify()

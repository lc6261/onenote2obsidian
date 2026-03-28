# -*- coding: utf-8 -*-
"""
一键全流程：解压 → 转换 → 清理

用法：
  python full_pipeline.py           # 全流程
  python full_pipeline.py --extract # 包含解压 .onepkg
"""
import os, sys, shutil, argparse, datetime

sys.stdout.reconfigure(encoding='utf-8')

from config import ONEPKG_FILE, EXTRACTED_DIR, OUTPUT_DIR


def main():
    parser = argparse.ArgumentParser(description='OneNote → Obsidian 全流程')
    parser.add_argument('--extract', action='store_true', help='包含解压 .onepkg 步骤')
    parser.add_argument('--clean-only', action='store_true', help='只清理，不转换')
    args = parser.parse_args()

    print("=" * 50)
    print("OneNote → Obsidian 全流程")
    print(f"时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"输出: {OUTPUT_DIR}")
    print("=" * 50)

    if args.clean_only:
        from cleanup import clean_file_contents, fix_problem_filenames, delete_empty_folders, final_verify
        clean_file_contents()
        fix_problem_filenames()
        delete_empty_folders()
        final_verify()
        return

    # Step 1: 解压
    if args.extract:
        print("\n[1/3] 解压 .onepkg...")
        import cabfile
        os.makedirs(EXTRACTED_DIR, exist_ok=True)
        with cabfile.CabFile(ONEPKG_FILE) as cf:
            cf.extractall(EXTRACTED_DIR)
        one_count = sum(1 for r, d, fs in os.walk(EXTRACTED_DIR) for f in fs if f.endswith('.one'))
        print(f"  解压完成: {one_count} 个 .one 文件")

    # Step 2: 转换
    print("\n[2/3] 转换 .one → .md...")
    if os.path.exists(OUTPUT_DIR):
        print(f"  清空旧输出: {OUTPUT_DIR}")
        shutil.rmtree(OUTPUT_DIR)

    from convert import convert
    convert()

    # Step 3: 清理
    print("\n[3/3] 清理...")
    from cleanup import clean_file_contents, fix_problem_filenames, delete_empty_folders, final_verify
    clean_file_contents()
    fix_problem_filenames()
    delete_empty_folders()
    final_verify()

    print("\n" + "=" * 50)
    print("🎉 全流程完成!")
    print(f"输出目录: {OUTPUT_DIR}")
    print("=" * 50)


if __name__ == '__main__':
    main()

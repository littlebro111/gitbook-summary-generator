# genSummary.py
import argparse
import os
import re
from typing import List, Optional, TextIO


class GitBookSummaryGenerator:
    """
    GitBook Summary Generator - 自动生成 GitBook 的 SUMMARY.md 文件
    """

    # 需要忽略的文件名
    IGNORED_FILES = {'SUMMARY.md', 'SUMMARY-GitBook-auto-summary.md'}

    # 需要忽略的目录名
    IGNORED_DIRECTORIES = {'.git', 'tmp', '__pycache__', 'img', 'gitbook-summary-generator'}

    # 支持的 Markdown 扩展名
    MARKDOWN_EXTENSIONS = {'.md', '.markdown'}

    # 需要放在最后的特殊目录名
    SPECIAL_LAST_DIRECTORIES = {'other', 'others', '其它', '其他', '杂项'}

    def __init__(self, root_directory: str, overwrite: bool = False, append: bool = False):
        """
        初始化 GitBookSummaryGenerator

        Args:
            root_directory: GitBook 根目录路径
            overwrite: 是否覆盖原有 SUMMARY.md
            append: 是否追加模式
        """
        if not os.path.isdir(root_directory):
            raise ValueError(f"目录不存在: {root_directory}")

        self.root_directory = os.path.abspath(root_directory)
        self.overwrite = overwrite
        self.append = append
        self.former_summary_content: List[str] = []

        if append and os.path.exists(self._get_summary_path()):
            try:
                with open(self._get_summary_path(), 'r', encoding='utf-8') as f:
                    self.former_summary_content = f.readlines()
            except IOError as e:
                print(f"警告: 无法读取现有 SUMMARY.md 文件: {e}")

    def _get_summary_path(self) -> str:
        """获取 SUMMARY.md 文件路径"""
        if self.overwrite or not os.path.exists(os.path.join(self.root_directory, 'SUMMARY.md')):
            return os.path.join(self.root_directory, 'SUMMARY.md')
        else:
            return os.path.join(self.root_directory, 'SUMMARY-GitBook-auto-summary.md')

    def _has_markdown_files(self, directory: str) -> bool:
        """
        检查目录中是否包含 Markdown 文件

        Args:
            directory: 要检查的目录路径

        Returns:
            bool: 如果包含 Markdown 文件返回 True，否则返回 False
        """
        try:
            for root, _, files in os.walk(directory):
                for file in files:
                    if self._is_markdown_file(file) is not None:
                        return True
            return False
        except OSError as e:
            print(f"警告: 无法访问目录 {directory}: {e}")
            return False

    def _is_markdown_file(self, filename: str) -> Optional[str]:
        """
        判断是否为 Markdown 文件，如果是则返回不带扩展名的文件名

        Args:
            filename: 文件名

        Returns:
            str: 不带扩展名的文件名，如果不是 Markdown 文件则返回 None
        """
        # 获取文件扩展名
        _, ext = os.path.splitext(filename)
        if ext.lower() not in self.MARKDOWN_EXTENSIONS:
            return None

        # 返回不带扩展名的文件名
        return os.path.splitext(filename)[0]

    def _sort_files_and_dirs(self, items: List[str], parent_directory: str) -> List[str]:
        """
        排序文件和目录列表，文件在前，目录在后，均按字母顺序排列
        特殊目录（如"其他"）放在同级目录的最后

        Args:
            items: 文件和目录名列表
            parent_directory: 父目录路径

        Returns:
            List[str]: 排序后的文件和目录列表
        """
        files = []
        directories = []
        special_directories = []

        for item in items:
            path = os.path.join(parent_directory, item)
            try:
                if os.path.isdir(path):
                    # 检查是否为需要忽略的目录
                    if item in self.IGNORED_DIRECTORIES:
                        continue

                    # 检查是否为特殊目录（需要放在最后）
                    if item.lower() in self.SPECIAL_LAST_DIRECTORIES:
                        special_directories.append(item)
                    else:
                        directories.append(item)
                else:
                    # 文件处理
                    files.append(item)
            except OSError as e:
                print(f"警告: 无法访问路径 {path}: {e}")
                continue

        # 分别对文件和目录进行排序
        sorted_files = sorted(files, key=str.lower)
        sorted_directories = sorted(directories, key=str.lower)
        sorted_special_directories = sorted(special_directories, key=str.lower)

        # 文件在前，普通目录在中，特殊目录在后
        return sorted_files + sorted_directories + sorted_special_directories

    def _get_existing_title(self, relative_path: str) -> Optional[str]:
        """
        从原有 SUMMARY.md 中查找文件对应的标题

        Args:
            relative_path: 文件的相对路径

        Returns:
            str: 原有的标题，如果未找到则返回 None
        """
        # 规范化路径分隔符为正斜杠
        normalized_path = relative_path.replace('\\', '/')

        # 对路径进行转义处理
        escaped_path = re.escape(normalized_path)

        # 匹配完整的Markdown链接格式: [title](path)
        # 使用行首行尾锚点确保精确匹配
        pattern = re.compile(rf'^\s*-\s+\[(.*?)\]\({escaped_path}\)\s*$')

        for line in self.former_summary_content:
            match = pattern.search(line)
            if match:
                return match.group(1)

        # 如果精确匹配失败，尝试宽松匹配
        loose_pattern = re.compile(rf'\[(.*?)\]\({escaped_path}\)')
        for line in self.former_summary_content:
            match = loose_pattern.search(line)
            if match:
                return match.group(1)

        return None

    def _write_entry(self, output_file: TextIO, title: str, path: Optional[str] = None, depth: int = 0) -> None:
        """
        写入条目到 SUMMARY.md 文件

        Args:
            output_file: 输出文件对象
            title: 条目标题
            path: 文件相对路径（如果是目录则为None）
            depth: 缩进深度
        """
        indent = '  ' * depth
        if path is None:
            # 目录条目
            output_file.write(f'{indent}- {title}\n')
        else:
            # 文件条目
            normalized_path = path.replace('\\', '/')
            output_file.write(f'{indent}- [{title}]({normalized_path})\n')

    def _should_ignore_file(self, filename: str, depth: int) -> bool:
        """
        判断是否应该忽略该文件

        Args:
            filename: 文件名
            depth: 当前目录深度

        Returns:
            bool: 如果应该忽略返回 True，否则返回 False
        """
        return filename in self.IGNORED_FILES and depth == 0

    def _should_ignore_directory(self, directory_name: str) -> bool:
        """
        判断是否应该忽略该目录

        Args:
            directory_name: 目录名

        Returns:
            bool: 如果应该忽略返回 True，否则返回 False
        """
        return directory_name in self.IGNORED_DIRECTORIES

    def _is_special_last_directory(self, directory_name: str) -> bool:
        """
        判断是否为需要放在最后的特殊目录

        Args:
            directory_name: 目录名

        Returns:
            bool: 如果是特殊目录返回 True，否则返回 False
        """
        return directory_name.lower() in self.SPECIAL_LAST_DIRECTORIES

    def _generate_summary_recursive(self, directory: str, output_file: TextIO, depth: int = 0) -> None:
        """
        递归生成目录结构

        Args:
            directory: 当前处理的目录
            output_file: 输出文件对象
            depth: 当前目录深度（用于缩进）
        """
        try:
            items = self._sort_files_and_dirs(os.listdir(directory), directory)
        except OSError as e:
            print(f"警告: 无法列出目录 {directory} 的内容: {e}")
            return

        for item in items:
            print(f'Processing {item}')  # 输出日志
            item_path = os.path.join(directory, item)

            try:
                if os.path.isdir(item_path):
                    # 处理目录
                    if self._has_markdown_files(item_path) and not self._should_ignore_directory(item):
                        self._write_entry(output_file, item, None, depth)
                        self._generate_summary_recursive(item_path, output_file, depth + 1)
                else:
                    # 处理文件
                    filename_without_ext = self._is_markdown_file(item)
                    if filename_without_ext and not self._should_ignore_file(item, depth):
                        relative_path = os.path.relpath(item_path, self.root_directory)

                        # 获取显示标题
                        if self.append:
                            title = self._get_existing_title(relative_path) or filename_without_ext
                        else:
                            title = filename_without_ext

                        self._write_entry(output_file, title, relative_path, depth)
            except OSError as e:
                print(f"警告: 处理 {item_path} 时出错: {e}")
                continue

    def generate(self) -> None:
        """生成 SUMMARY.md 文件"""
        summary_path = self._get_summary_path()

        try:
            with open(summary_path, 'w', encoding='utf-8') as output_file:
                output_file.write('# Summary\n\n')
                self._generate_summary_recursive(self.root_directory, output_file)
        except IOError as e:
            raise RuntimeError(f"无法写入文件 {summary_path}: {e}")

        print('GitBook auto summary finished :)')


def main():
    parser = argparse.ArgumentParser(description='GitBook Summary Generator')
    parser.add_argument('-o', '--overwrite',
                        help='overwrite on SUMMARY.md',
                        action="store_true")
    parser.add_argument('-a', '--append',
                        help='append on SUMMARY.md',
                        action="store_true")
    parser.add_argument('directory',
                        help='the directory of your GitBook root')

    args = parser.parse_args()

    # 输出操作信息
    print(f'GitBook auto summary: {args.directory}', end=' ')
    if args.overwrite:
        print('--overwrite', end=' ')
    if args.append:
        print('--append', end=' ')
    print()

    try:
        # 创建生成器并执行
        generator = GitBookSummaryGenerator(
            root_directory=args.directory,
            overwrite=args.overwrite,
            append=args.append
        )
        generator.generate()
    except Exception as e:
        print(f'错误: {e}')
        return 1

    return 0


if __name__ == '__main__':
    exit(main())

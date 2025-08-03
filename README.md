# GitBook Summary Generator

![Python](https://img.shields.io/badge/python-3.6%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

GitBook Summary Generator 是一个自动生成 GitBook `SUMMARY.md` 文件的工具。它可以递归扫描目录结构，自动识别 Markdown 文件，并生成符合 GitBook 规范的目录结构。

## 功能特性

- 🔄 自动递归扫描目录结构
- 📝 智能识别 Markdown 文件（支持 `.md` 和 `.markdown` 扩展名）
- 📂 按字母顺序排列文件和目录（文件在前，目录在后）
- 🎯 特殊目录置底功能（如 "其他"、"other" 等目录自动放在同级最后）
- 🚫 目录/文件过滤功能（可忽略 `.git`、`tmp`、`img` 等目录）
- 🔁 保留原有标题功能（append 模式）
- 🔄 覆盖或新建模式选择
- 🌐 跨平台支持（Windows/Linux/macOS）

## 安装要求

- Python 3.6 或更高版本

## 安装

直接下载 `genSummary.py` 文件即可使用，无需额外安装依赖。

## 使用方法

### 基本用法

```bash
python genSummary.py <目录路径>
```

### 参数说明

- `-o, --overwrite`: 覆盖模式，直接覆盖原有的 `SUMMARY.md`
- `-a, --append`: 追加模式，保留原有 `SUMMARY.md` 中的标题
- `<directory>`: GitBook 根目录路径

### 使用示例

```bash
# 基本使用（安全模式，不覆盖原文件）
python genSummary.py .
# 覆盖模式（直接更新 SUMMARY.md）
python genSummary.py -o .
# 追加模式（保留原有标题）
python genSummary.py -a .
# 同时使用覆盖和追加模式（实际等同于只使用覆盖）
python genSummary.py -o -a .
```

## 配置说明

代码中可以自定义以下配置：

```python
# 需要忽略的文件名
IGNORED_FILES = {'SUMMARY.md', 'SUMMARY-GitBook-auto-summary.md'}
# 需要忽略的目录名
IGNORED_DIRECTORIES = {'.git', 'tmp', 'pycache', 'img'}
# 支持的 Markdown 扩展名
MARKDOWN_EXTENSIONS = {'.md', '.markdown'}
# 需要放在最后的特殊目录名
SPECIAL_LAST_DIRECTORIES = {'other', 'others', '其它', '其他', '杂项'}
```

## 工作原理

1. **扫描目录**: 递归扫描指定目录下的所有文件和子目录
2. **过滤文件**: 根据配置忽略特定文件和目录
3. **识别Markdown**: 识别 `.md` 和 `.markdown` 文件
4. **排序处理**: 按字母顺序排列，文件在前目录在后，特殊目录置底
5. **生成目录**: 生成符合 GitBook 规范的 `SUMMARY.md` 文件

## 输出文件

根据不同的参数，工具会生成不同的输出文件：

- **无参数或文件已存在**: 生成 `SUMMARY-GitBook-auto-summary.md`
- **使用 `-o` 参数或文件不存在**: 生成 `SUMMARY.md`

## 注意事项

1. 在使用 `-a` (append) 模式时，工具会读取原有 `SUMMARY.md` 中的标题，保持标题的一致性
2. 同名文件在不同目录下可以正确识别和处理
3. 路径分隔符会自动统一为正斜杠 [/](file://E:\Codes\Python\tmpProject\Poc.py) 格式
4. 工具会自动忽略没有 Markdown 文件的空目录

## 开发者说明

### 代码结构

- `GitBookSummaryGenerator` 类：核心功能实现
- `main()` 函数：命令行接口处理
- 各种辅助方法：文件处理、路径处理、正则匹配等

### 主要方法

- `_generate_summary_recursive()`: 递归生成目录结构
- `_get_existing_title()`: 获取原有文件标题（append 模式）
- `_sort_files_and_dirs()`: 文件和目录排序
- `_write_entry()`: 写入目录条目

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个工具。


<div align="center">

# 🚀 SmartSnippet

**轻量级智能代码片段管理引擎**

*Lightweight Intelligent Code Snippet Management Engine*

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Cross--Platform-lightgrey.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

## 简体中文

### 🎉 项目介绍

**SmartSnippet** 是一个为开发者打造的轻量级、零依赖的智能代码片段管理工具。它能够帮助你高效地保存、组织和检索代码片段，让代码复用变得前所未有的简单。

#### 💡 灵感来源

在日常开发中，我们经常遇到这样的问题：
- 写过的优秀代码散落在各个项目中，难以找到
- 收藏的代码片段缺乏有效的组织和标签
- 搜索代码时只能依靠模糊的记忆和文件名

SmartSnippet 正是为解决这些痛点而生。它提供智能标签提取、全文搜索、自动语言检测等功能，让你的代码片段管理变得井井有条。

#### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🎯 **零依赖** | 纯 Python 标准库实现，无需安装任何第三方包 |
| 🔍 **智能搜索** | 支持中英文全文搜索，FTS + LIKE 混合策略 |
| 🏷️ **自动标签** | 智能提取代码标签（框架、功能类型等） |
| 🌐 **语言检测** | 自动识别 50+ 种编程语言 |
| 🔐 **自动去重** | 基于代码内容哈希，自动检测重复代码 |
| 📊 **使用统计** | 追踪代码片段使用频率，发现你的核心代码 |
| 🗄️ **本地存储** | SQLite 本地存储，数据安全私密 |
| ⚡ **极速响应** | 优化的数据库查询，毫秒级响应 |

### 🚀 快速开始

#### 环境要求

- Python 3.8 或更高版本
- 支持 macOS、Linux、Windows

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/SmartSnippet.git
cd SmartSnippet

# 安装（可选）
pip install -e .
```

#### 基本使用

```bash
# 添加代码片段
python main.py add -t "快速排序" -c "def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)" -l python

# 搜索代码片段
python main.py search "排序"

# 按语言列出
python main.py list --language python

# 查看统计
python main.py stats
```

### 📖 详细使用指南

#### 添加代码片段

```bash
# 基本添加
python main.py add -t "标题" -c "代码内容"

# 完整参数
python main.py add \
  -t "API请求示例" \
  -c "import requests; response = requests.get('https://api.example.com')" \
  -l python \
  -d "使用requests库发送GET请求" \
  --tags "api,http,requests" \
  -f /path/to/source.py
```

#### 搜索功能

```bash
# 关键词搜索
python main.py search "function"

# 指定语言
python main.py search "排序" -l python

# 指定标签
python main.py search "" --tags "api,async"

# 限制结果数量
python main.py search "test" -n 5
```

#### 管理代码片段

```bash
# 列出所有片段
python main.py list

# 获取单个片段
python main.py get 1

# 删除片段
python main.py delete 1

# 查看热门标签
python main.py tags
```

### 💡 设计思路与迭代规划

#### 技术选型原因

- **Python 标准库**：确保零依赖，开箱即用
- **SQLite**：轻量级本地数据库，无需额外服务
- **FTS5**：SQLite 内置全文搜索，支持高效文本检索

#### 后续功能迭代计划

- [ ] 代码片段导入/导出（JSON、XML 格式）
- [ ] 与 VS Code、JetBrains 等 IDE 集成
- [ ] 代码语法高亮显示
- [ ] 代码片段分享功能
- [ ] Web 界面管理

### 📦 打包与部署

```bash
# 构建分发包
make build

# 运行测试
make test

# 清理构建文件
make clean
```

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

---

## 繁體中文

### 🎉 專案介紹

**SmartSnippet** 是一個為開發者打造的輕量級、零依賴的智能程式碼片段管理工具。它能夠幫助你高效地儲存、組織和檢索程式碼片段，讓程式碼複用變得前所未有的簡單。

#### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🎯 **零依賴** | 純 Python 標準庫實現，無需安裝任何第三方套件 |
| 🔍 **智能搜尋** | 支援中英文全文搜尋，FTS + LIKE 混合策略 |
| 🏷️ **自動標籤** | 智能提取程式碼標籤（框架、功能類型等） |
| 🌐 **語言檢測** | 自動識別 50+ 種程式語言 |
| 🔐 **自動去重** | 基於程式碼內容雜湊，自動檢測重複程式碼 |
| 📊 **使用統計** | 追蹤程式碼片段使用頻率，發現你的核心程式碼 |
| 🗄️ **本地儲存** | SQLite 本地儲存，資料安全私密 |
| ⚡ **極速響應** | 優化的資料庫查詢，毫秒級響應 |

### 🚀 快速開始

#### 安裝

```bash
git clone https://github.com/gitstq/SmartSnippet.git
cd SmartSnippet
pip install -e .
```

#### 基本使用

```bash
# 新增程式碼片段
python main.py add -t "快速排序" -c "def quicksort(arr): ..." -l python

# 搜尋程式碼片段
python main.py search "排序"

# 按語言列出
python main.py list --language python
```

---

## English

### 🎉 Introduction

**SmartSnippet** is a lightweight, zero-dependency intelligent code snippet management tool designed for developers. It helps you efficiently save, organize, and retrieve code snippets, making code reuse easier than ever before.

#### 💡 Motivation

In daily development, we often face these problems:
- Excellent code written is scattered across various projects, hard to find
- Collected code snippets lack effective organization and tags
- Searching code relies only on fuzzy memory and filenames

SmartSnippet is born to solve these pain points. It provides intelligent tag extraction, full-text search, automatic language detection, and more, making your code snippet management organized.

#### ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🎯 **Zero Dependencies** | Pure Python standard library, no third-party packages needed |
| 🔍 **Smart Search** | Full-text search in Chinese and English, FTS + LIKE hybrid strategy |
| 🏷️ **Auto Tagging** | Intelligent extraction of code tags (frameworks, function types, etc.) |
| 🌐 **Language Detection** | Automatic recognition of 50+ programming languages |
| 🔐 **Auto Deduplication** | Hash-based content deduplication |
| 📊 **Usage Statistics** | Track snippet usage frequency |
| 🗄️ **Local Storage** | SQLite local storage, data stays private |
| ⚡ **Lightning Fast** | Optimized database queries, millisecond response |

### 🚀 Quick Start

#### Requirements

- Python 3.8 or higher
- Supports macOS, Linux, Windows

#### Installation

```bash
# Clone repository
git clone https://github.com/gitstq/SmartSnippet.git
cd SmartSnippet

# Install (optional)
pip install -e .
```

#### Basic Usage

```bash
# Add a snippet
python main.py add -t "Quick Sort" -c "def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)" -l python

# Search snippets
python main.py search "sort"

# List by language
python main.py list --language python

# View statistics
python main.py stats
```

### 📖 Detailed Usage Guide

#### Adding Snippets

```bash
# Basic add
python main.py add -t "Title" -c "code content"

# Full parameters
python main.py add \
  -t "API Request Example" \
  -c "import requests; response = requests.get('https://api.example.com')" \
  -l python \
  -d "Send GET request using requests library" \
  --tags "api,http,requests" \
  -f /path/to/source.py
```

#### Search Functionality

```bash
# Keyword search
python main.py search "function"

# Filter by language
python main.py search "sort" -l python

# Filter by tags
python main.py search "" --tags "api,async"

# Limit results
python main.py search "test" -n 5
```

#### Managing Snippets

```bash
# List all snippets
python main.py list

# Get single snippet
python main.py get 1

# Delete snippet
python main.py delete 1

# View popular tags
python main.py tags
```

### 💡 Design Philosophy & Roadmap

#### Technical Choices

- **Python Standard Library**: Ensures zero dependencies, works out of the box
- **SQLite**: Lightweight local database, no additional services needed
- **FTS5**: SQLite built-in full-text search, supports efficient text retrieval

#### Future Roadmap

- [ ] Import/Export snippets (JSON, XML formats)
- [ ] IDE integration (VS Code, JetBrains)
- [ ] Code syntax highlighting
- [ ] Snippet sharing functionality
- [ ] Web interface management

### 📦 Packaging & Deployment

```bash
# Build distribution package
make build

# Run tests
make test

# Clean build files
make clean
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit Issues and Pull Requests.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

### 📄 License

This project is licensed under the [MIT](LICENSE) License.

---

<div align="center">

Made with ❤️ by SmartSnippet Team

</div>

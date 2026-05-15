#!/usr/bin/env python3
"""
SmartSnippet - 轻量级智能代码片段管理引擎
Lightweight Intelligent Code Snippet Management Engine

一个零依赖的本地代码片段管理工具，支持语义搜索、智能标签、多语言语法高亮。
A zero-dependency local code snippet manager with semantic search, smart tagging, and syntax highlighting.
"""

import sqlite3
import json
import hashlib
import re
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path

__version__ = "1.0.0"
__author__ = "SmartSnippet Team"

# 数据库路径
DB_PATH = Path.home() / ".smartsnippet" / "snippets.db"

# 语言检测映射
LANGUAGE_MAP = {
    '.py': 'python',
    '.js': 'javascript',
    '.ts': 'typescript',
    '.jsx': 'jsx',
    '.tsx': 'tsx',
    '.java': 'java',
    '.c': 'c',
    '.cpp': 'cpp',
    '.h': 'c',
    '.hpp': 'cpp',
    '.go': 'go',
    '.rs': 'rust',
    '.rb': 'ruby',
    '.php': 'php',
    '.swift': 'swift',
    '.kt': 'kotlin',
    '.scala': 'scala',
    '.r': 'r',
    '.m': 'matlab',
    '.sh': 'bash',
    '.bash': 'bash',
    '.zsh': 'zsh',
    '.fish': 'fish',
    '.ps1': 'powershell',
    '.sql': 'sql',
    '.html': 'html',
    '.htm': 'html',
    '.xml': 'xml',
    '.css': 'css',
    '.scss': 'scss',
    '.sass': 'sass',
    '.less': 'less',
    '.json': 'json',
    '.yaml': 'yaml',
    '.yml': 'yaml',
    '.toml': 'toml',
    '.ini': 'ini',
    '.cfg': 'ini',
    '.conf': 'ini',
    '.md': 'markdown',
    '.markdown': 'markdown',
    '.dockerfile': 'dockerfile',
    '.vue': 'vue',
    '.svelte': 'svelte',
    '.lua': 'lua',
    '.pl': 'perl',
    '.pm': 'perl',
    '.t': 'perl',
    '.ex': 'elixir',
    '.exs': 'elixir',
    '.erl': 'erlang',
    '.hs': 'haskell',
    '.lhs': 'haskell',
    '.clj': 'clojure',
    '.cljs': 'clojure',
    '.elm': 'elm',
    '.fs': 'fsharp',
    '.fsx': 'fsharp',
    '.ml': 'ocaml',
    '.mli': 'ocaml',
    '.nim': 'nim',
    '.cr': 'crystal',
    '.v': 'v',
    '.zig': 'zig',
    '.dart': 'dart',
    '.groovy': 'groovy',
    '.gradle': 'gradle',
    '.tf': 'terraform',
    '.hcl': 'hcl',
    '.proto': 'protobuf',
    '.graphql': 'graphql',
    '.prisma': 'prisma',
}

# 关键字提取的常用停用词
STOP_WORDS = {
    'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
    'ought', 'used', 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by',
    'from', 'as', 'into', 'through', 'during', 'before', 'after', 'above',
    'below', 'between', 'under', 'and', 'but', 'or', 'yet', 'so', 'if',
    'because', 'although', 'though', 'while', 'where', 'when', 'that',
    'which', 'who', 'whom', 'whose', 'what', 'this', 'these', 'those',
    'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her',
    'us', 'them', 'my', 'your', 'his', 'its', 'our', 'their', 'mine',
    'yours', 'hers', 'ours', 'theirs', 'myself', 'yourself', 'himself',
    'herself', 'itself', 'ourselves', 'yourselves', 'themselves',
    # 代码常用词
    'def', 'function', 'class', 'return', 'if', 'else', 'elif', 'for',
    'while', 'try', 'except', 'catch', 'finally', 'import', 'from',
    'const', 'let', 'var', 'async', 'await', 'new', 'this', 'self',
    'true', 'false', 'null', 'none', 'undefined', 'pass', 'continue',
    'break', 'yield', 'lambda', 'and', 'not', 'or', 'in', 'is', 'print',
}


class SmartSnippetDB:
    """智能代码片段数据库管理类"""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        """初始化数据库表结构"""
        cursor = self.conn.cursor()

        # 代码片段主表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS snippets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                code TEXT NOT NULL,
                language TEXT,
                description TEXT,
                tags TEXT,  -- JSON array
                source_file TEXT,
                line_start INTEGER,
                line_end INTEGER,
                hash TEXT UNIQUE,  -- 代码内容哈希，用于去重
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usage_count INTEGER DEFAULT 0,
                last_used_at TIMESTAMP
            )
        ''')

        # 全文搜索虚拟表
        cursor.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS snippets_fts USING fts5(
                title,
                code,
                description,
                content='snippets',
                content_rowid='id'
            )
        ''')

        # 触发器：保持FTS索引同步
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS snippets_ai AFTER INSERT ON snippets BEGIN
                INSERT INTO snippets_fts(rowid, title, code, description)
                VALUES (new.id, new.title, new.code, new.description);
            END
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS snippets_ad AFTER DELETE ON snippets BEGIN
                INSERT INTO snippets_fts(snippets_fts, rowid, title, code, description)
                VALUES ('delete', old.id, old.title, old.code, old.description);
            END
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS snippets_au AFTER UPDATE ON snippets BEGIN
                INSERT INTO snippets_fts(snippets_fts, rowid, title, code, description)
                VALUES ('delete', old.id, old.title, old.code, old.description);
                INSERT INTO snippets_fts(rowid, title, code, description)
                VALUES (new.id, new.title, new.code, new.description);
            END
        ''')

        # 标签统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tag_stats (
                tag TEXT PRIMARY KEY,
                count INTEGER DEFAULT 1,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.conn.commit()

    def add_snippet(self, title: str, code: str, language: Optional[str] = None,
                    description: str = "", tags: Optional[List[str]] = None,
                    source_file: Optional[str] = None,
                    line_start: Optional[int] = None,
                    line_end: Optional[int] = None) -> int:
        """添加代码片段"""
        # 自动检测语言
        if language is None and source_file:
            language = self._detect_language(source_file)

        # 计算哈希用于去重
        code_hash = hashlib.sha256(code.strip().encode()).hexdigest()[:32]

        # 自动提取标签
        auto_tags = self._extract_tags(code, title, description)
        if tags:
            auto_tags.update(tags)
        tags_json = json.dumps(list(auto_tags))

        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO snippets (title, code, language, description, tags,
                                    source_file, line_start, line_end, hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, code, language, description, tags_json, source_file,
                  line_start, line_end, code_hash))
            self.conn.commit()
            snippet_id = cursor.lastrowid

            # 更新标签统计
            self._update_tag_stats(auto_tags)

            return snippet_id
        except sqlite3.IntegrityError:
            # 重复代码，返回已存在的ID
            cursor.execute('SELECT id FROM snippets WHERE hash = ?', (code_hash,))
            return cursor.fetchone()[0]

    def _detect_language(self, filepath: str) -> Optional[str]:
        """根据文件路径检测编程语言"""
        path = Path(filepath)
        ext = path.suffix.lower()

        # 检查文件名是否是Dockerfile等特殊文件
        filename = path.name.lower()
        if filename == 'dockerfile':
            return 'dockerfile'
        if filename == 'makefile':
            return 'makefile'
        if filename.endswith('.gitignore'):
            return 'gitignore'

        return LANGUAGE_MAP.get(ext)

    def _extract_tags(self, code: str, title: str, description: str) -> set:
        """从代码和描述中提取智能标签"""
        tags = set()

        # 合并文本进行分析
        text = f"{title} {description} {code}".lower()

        # 检测框架/库
        framework_patterns = {
            'react': r'\breact\b|\busestate\b|\buseeffect\b',
            'vue': r'\bvue\b|\bcomputed\b|\bwatch\b',
            'angular': r'\bangular\b|\b@Component\b',
            'django': r'\bdjango\b|\bmodels\.\b|\bviews\.\b',
            'flask': r'\bflask\b|\b@app\.route\b',
            'fastapi': r'\bfastapi\b|\b@app\.get\b',
            'express': r'\bexpress\b|\bapp\.(get|post|put|delete)\b',
            'spring': r'\bspring\b|\b@SpringBoot\b',
            'laravel': r'\blaravel\b',
            'rails': r'\brails\b|\bActiveRecord\b',
            'numpy': r'\bnumpy\b|\bnp\b',
            'pandas': r'\bpandas\b|\bpd\b',
            'tensorflow': r'\btensorflow\b|\btf\b',
            'pytorch': r'\btorch\b|\bnn\.Module\b',
            'axios': r'\baxios\b',
            'requests': r'\brequests\b',
            'sqlalchemy': r'\bsqlalchemy\b',
            'docker': r'\bdocker\b|\bFROM\s+\w+\b',
            'kubernetes': r'\bkubernetes\b|\bk8s\b',
            'aws': r'\baws\b|\bboto3\b',
            'google-cloud': r'\bgcp\b|\bgoogle\.cloud\b',
            'azure': r'\bazure\b',
        }

        for tag, pattern in framework_patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                tags.add(tag)

        # 检测功能类型
        if re.search(r'\b(def|function)\s+\w*test\w*\b', text):
            tags.add('testing')
        if re.search(r'\bclass\s+\w+\b', text):
            tags.add('class')
        if re.search(r'\b(def|function)\s+\w+\s*\(', text):
            tags.add('function')
        if re.search(r'\b(if|else|elif|switch)\b', text):
            tags.add('control-flow')
        if re.search(r'\b(for|while|each)\b', text):
            tags.add('loop')
        if re.search(r'\b(try|catch|except|finally)\b', text):
            tags.add('error-handling')
        if re.search(r'\b(import|require|from)\b', text):
            tags.add('import')
        if re.search(r'\b(api|rest|http|endpoint)\b', text, re.IGNORECASE):
            tags.add('api')
        if re.search(r'\b(database|sql|query|select|insert)\b', text, re.IGNORECASE):
            tags.add('database')
        if re.search(r'\b(regex|match|search|pattern)\b', text, re.IGNORECASE):
            tags.add('regex')
        if re.search(r'\b(json|xml|yaml|csv)\b', text, re.IGNORECASE):
            tags.add('data-format')
        if re.search(r'\b(async|await|promise|callback)\b', text):
            tags.add('async')

        return tags

    def _update_tag_stats(self, tags: set):
        """更新标签统计"""
        cursor = self.conn.cursor()
        for tag in tags:
            cursor.execute('''
                INSERT INTO tag_stats (tag, count) VALUES (?, 1)
                ON CONFLICT(tag) DO UPDATE SET
                    count = count + 1,
                    last_used = CURRENT_TIMESTAMP
            ''', (tag,))
        self.conn.commit()

    def search(self, query: str, language: Optional[str] = None,
               tags: Optional[List[str]] = None, limit: int = 20) -> List[Dict]:
        """搜索代码片段（支持中英文）"""
        cursor = self.conn.cursor()

        if query:
            # 尝试FTS搜索（适用于英文）
            try:
                cursor.execute('''
                    SELECT s.* FROM snippets s
                    JOIN snippets_fts fts ON s.id = fts.rowid
                    WHERE snippets_fts MATCH ?
                ''', (query,))
                rows = cursor.fetchall()
            except sqlite3.OperationalError:
                rows = []

            # 如果没有结果，使用LIKE模糊搜索（支持中文）
            if not rows:
                pattern = f'%{query}%'
                cursor.execute('''
                    SELECT * FROM snippets
                    WHERE title LIKE ? OR code LIKE ? OR description LIKE ?
                ''', (pattern, pattern, pattern))
                rows = cursor.fetchall()
        else:
            cursor.execute('SELECT * FROM snippets WHERE 1=1')
            rows = cursor.fetchall()

        results = []

        for row in rows:
            snippet = dict(row)
            snippet['tags'] = json.loads(snippet['tags'] or '[]')

            # 语言过滤
            if language and snippet['language'] != language:
                continue

            # 标签过滤
            if tags and not any(tag in snippet['tags'] for tag in tags):
                continue

            results.append(snippet)

            if len(results) >= limit:
                break

        return results

    def get_snippet(self, snippet_id: int) -> Optional[Dict]:
        """获取单个代码片段"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM snippets WHERE id = ?', (snippet_id,))
        row = cursor.fetchone()

        if row:
            snippet = dict(row)
            snippet['tags'] = json.loads(snippet['tags'] or '[]')

            # 更新使用统计
            cursor.execute('''
                UPDATE snippets
                SET usage_count = usage_count + 1,
                    last_used_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (snippet_id,))
            self.conn.commit()

            return snippet
        return None

    def update_snippet(self, snippet_id: int, **kwargs) -> bool:
        """更新代码片段"""
        allowed_fields = ['title', 'code', 'language', 'description', 'tags']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not updates:
            return False

        # 处理tags
        if 'tags' in updates and isinstance(updates['tags'], list):
            updates['tags'] = json.dumps(updates['tags'])

        # 更新哈希
        if 'code' in updates:
            updates['hash'] = hashlib.sha256(
                updates['code'].strip().encode()).hexdigest()[:32]

        updates['updated_at'] = datetime.now().isoformat()

        cursor = self.conn.cursor()
        set_clause = ', '.join(f'{k} = ?' for k in updates.keys())
        values = list(updates.values()) + [snippet_id]

        sql = f"UPDATE snippets SET {set_clause} WHERE id = ?"
        cursor.execute(sql, values)
        self.conn.commit()

        return cursor.rowcount > 0

    def delete_snippet(self, snippet_id: int) -> bool:
        """删除代码片段"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM snippets WHERE id = ?', (snippet_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def list_snippets(self, language: Optional[str] = None,
                      limit: int = 50, offset: int = 0) -> List[Dict]:
        """列出代码片段"""
        cursor = self.conn.cursor()

        if language:
            cursor.execute('''
                SELECT * FROM snippets
                WHERE language = ?
                ORDER BY updated_at DESC
                LIMIT ? OFFSET ?
            ''', (language, limit, offset))
        else:
            cursor.execute('''
                SELECT * FROM snippets
                ORDER BY updated_at DESC
                LIMIT ? OFFSET ?
            ''', (limit, offset))

        rows = cursor.fetchall()
        results = []

        for row in rows:
            snippet = dict(row)
            snippet['tags'] = json.loads(snippet['tags'] or '[]')
            results.append(snippet)

        return results

    def get_stats(self) -> Dict:
        """获取统计信息"""
        cursor = self.conn.cursor()

        # 总片段数
        cursor.execute('SELECT COUNT(*) FROM snippets')
        total = cursor.fetchone()[0]

        # 语言分布
        cursor.execute('''
            SELECT language, COUNT(*) as count
            FROM snippets
            WHERE language IS NOT NULL
            GROUP BY language
            ORDER BY count DESC
        ''')
        languages = {row['language']: row['count'] for row in cursor.fetchall()}

        # 热门标签
        cursor.execute('''
            SELECT tag, count FROM tag_stats
            ORDER BY count DESC
            LIMIT 20
        ''')
        tags = {row['tag']: row['count'] for row in cursor.fetchall()}

        return {
            'total_snippets': total,
            'languages': languages,
            'top_tags': tags
        }

    def get_popular_tags(self, limit: int = 20) -> List[Tuple[str, int]]:
        """获取热门标签"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT tag, count FROM tag_stats
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,))
        return [(row['tag'], row['count']) for row in cursor.fetchall()]

    def close(self):
        """关闭数据库连接"""
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def format_snippet(snippet: Dict, show_code: bool = True) -> str:
    """格式化显示代码片段"""
    lines = []
    lines.append(f"\n{'='*60}")
    lines.append(f"📌 [{snippet['id']}] {snippet['title']}")

    if snippet.get('language'):
        lines.append(f"📝 Language: {snippet['language']}")

    if snippet.get('tags'):
        tags_str = ' '.join(f"#{tag}" for tag in snippet['tags'])
        lines.append(f"🏷️  Tags: {tags_str}")

    if snippet.get('description'):
        lines.append(f"💬 {snippet['description']}")

    if show_code and snippet.get('code'):
        lines.append(f"\n{'─'*60}")
        lines.append(snippet['code'])
        lines.append(f"{'─'*60}")

    if snippet.get('source_file'):
        lines.append(f"📁 Source: {snippet['source_file']}")
        if snippet.get('line_start'):
            lines.append(f"📍 Lines: {snippet['line_start']}-{snippet.get('line_end', snippet['line_start'])}")

    lines.append(f"📊 Used: {snippet.get('usage_count', 0)} times")
    lines.append(f"🕐 Created: {snippet.get('created_at', 'N/A')}")

    return '\n'.join(lines)


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description='SmartSnippet - 智能代码片段管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  %(prog)s add -t "快速排序" -c "def quicksort(arr):..." -l python
  %(prog)s search "quicksort"
  %(prog)s list --language python
  %(prog)s stats
        '''
    )

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # add 命令
    add_parser = subparsers.add_parser('add', help='添加代码片段')
    add_parser.add_argument('-t', '--title', required=True, help='标题')
    add_parser.add_argument('-c', '--code', required=True, help='代码内容')
    add_parser.add_argument('-l', '--language', help='编程语言')
    add_parser.add_argument('-d', '--description', help='描述')
    add_parser.add_argument('--tags', help='标签（逗号分隔）')
    add_parser.add_argument('-f', '--file', help='源文件路径')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索代码片段')
    search_parser.add_argument('query', help='搜索关键词')
    search_parser.add_argument('-l', '--language', help='语言过滤')
    search_parser.add_argument('--tags', help='标签过滤（逗号分隔）')
    search_parser.add_argument('-n', '--limit', type=int, default=10, help='结果数量')

    # list 命令
    list_parser = subparsers.add_parser('list', help='列出代码片段')
    list_parser.add_argument('-l', '--language', help='语言过滤')
    list_parser.add_argument('-n', '--limit', type=int, default=20, help='数量限制')

    # get 命令
    get_parser = subparsers.add_parser('get', help='获取单个代码片段')
    get_parser.add_argument('id', type=int, help='片段ID')

    # delete 命令
    delete_parser = subparsers.add_parser('delete', help='删除代码片段')
    delete_parser.add_argument('id', type=int, help='片段ID')

    # stats 命令
    stats_parser = subparsers.add_parser('stats', help='显示统计信息')

    # tags 命令
    tags_parser = subparsers.add_parser('tags', help='列出热门标签')
    tags_parser.add_argument('-n', '--limit', type=int, default=20, help='数量限制')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    with SmartSnippetDB() as db:
        if args.command == 'add':
            tags = args.tags.split(',') if args.tags else None
            snippet_id = db.add_snippet(
                title=args.title,
                code=args.code,
                language=args.language,
                description=args.description or '',
                tags=tags,
                source_file=args.file
            )
            print(f"✅ 代码片段已添加，ID: {snippet_id}")

        elif args.command == 'search':
            tags = args.tags.split(',') if args.tags else None
            results = db.search(
                query=args.query,
                language=args.language,
                tags=tags,
                limit=args.limit
            )
            if results:
                print(f"🔍 找到 {len(results)} 个结果：")
                for snippet in results:
                    print(format_snippet(snippet, show_code=False))
            else:
                print("❌ 未找到匹配的代码片段")

        elif args.command == 'list':
            snippets = db.list_snippets(language=args.language, limit=args.limit)
            if snippets:
                print(f"📋 共 {len(snippets)} 个代码片段：")
                for snippet in snippets:
                    print(format_snippet(snippet, show_code=False))
            else:
                print("📭 暂无代码片段")

        elif args.command == 'get':
            snippet = db.get_snippet(args.id)
            if snippet:
                print(format_snippet(snippet, show_code=True))
            else:
                print(f"❌ 未找到 ID 为 {args.id} 的代码片段")

        elif args.command == 'delete':
            if db.delete_snippet(args.id):
                print(f"✅ 已删除 ID 为 {args.id} 的代码片段")
            else:
                print(f"❌ 未找到 ID 为 {args.id} 的代码片段")

        elif args.command == 'stats':
            stats = db.get_stats()
            print("\n📊 SmartSnippet 统计信息")
            print(f"{'='*40}")
            print(f"总代码片段数: {stats['total_snippets']}")
            print(f"\n📚 语言分布:")
            for lang, count in list(stats['languages'].items())[:10]:
                print(f"  {lang}: {count}")
            print(f"\n🏷️ 热门标签:")
            for tag, count in list(stats['top_tags'].items())[:10]:
                print(f"  #{tag}: {count}")

        elif args.command == 'tags':
            tags = db.get_popular_tags(limit=args.limit)
            print("\n🏷️ 热门标签")
            print(f"{'='*40}")
            for tag, count in tags:
                print(f"  #{tag}: {count}")


if __name__ == '__main__':
    main()

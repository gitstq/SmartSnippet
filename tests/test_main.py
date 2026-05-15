#!/usr/bin/env python3
"""
SmartSnippet 单元测试
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import SmartSnippetDB, LANGUAGE_MAP


class TestSmartSnippetDB(unittest.TestCase):
    """测试 SmartSnippetDB 类"""

    def setUp(self):
        """每个测试前执行"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        self.db = SmartSnippetDB(self.db_path)

    def tearDown(self):
        """每个测试后执行"""
        self.db.close()
        shutil.rmtree(self.temp_dir)

    def test_add_snippet(self):
        """测试添加代码片段"""
        snippet_id = self.db.add_snippet(
            title="测试函数",
            code="def test(): pass",
            language="python",
            description="这是一个测试"
        )
        self.assertIsInstance(snippet_id, int)
        self.assertGreater(snippet_id, 0)

    def test_get_snippet(self):
        """测试获取代码片段"""
        snippet_id = self.db.add_snippet(
            title="测试函数",
            code="def hello(): return 'world'",
            language="python"
        )

        snippet = self.db.get_snippet(snippet_id)
        self.assertIsNotNone(snippet)
        self.assertEqual(snippet['title'], "测试函数")
        self.assertEqual(snippet['language'], "python")
        self.assertIn('def hello()', snippet['code'])

    def test_duplicate_detection(self):
        """测试重复代码检测"""
        code = "def unique(): pass"

        id1 = self.db.add_snippet(title="First", code=code)
        id2 = self.db.add_snippet(title="Second", code=code)

        # 应该返回相同的ID（去重）
        self.assertEqual(id1, id2)

    def test_search(self):
        """测试搜索功能"""
        self.db.add_snippet(
            title="快速排序",
            code="def quicksort(arr): ...",
            language="python",
            description="快速排序算法实现"
        )
        self.db.add_snippet(
            title="冒泡排序",
            code="def bubble_sort(arr): ...",
            language="python"
        )

        results = self.db.search("排序")
        self.assertGreaterEqual(len(results), 1)

    def test_language_filter(self):
        """测试语言过滤"""
        self.db.add_snippet(title="Python Code", code="print('hello')", language="python")
        self.db.add_snippet(title="JS Code", code="console.log('hello')", language="javascript")

        py_results = self.db.list_snippets(language="python")
        self.assertEqual(len(py_results), 1)
        self.assertEqual(py_results[0]['language'], "python")

    def test_delete_snippet(self):
        """测试删除代码片段"""
        snippet_id = self.db.add_snippet(title="To Delete", code="pass")

        result = self.db.delete_snippet(snippet_id)
        self.assertTrue(result)

        snippet = self.db.get_snippet(snippet_id)
        self.assertIsNone(snippet)

    def test_update_snippet(self):
        """测试更新代码片段"""
        snippet_id = self.db.add_snippet(title="Old Title", code="pass")

        result = self.db.update_snippet(snippet_id, title="New Title")
        self.assertTrue(result)

        snippet = self.db.get_snippet(snippet_id)
        self.assertEqual(snippet['title'], "New Title")

    def test_stats(self):
        """测试统计功能"""
        self.db.add_snippet(title="Test1", code="code1", language="python")
        self.db.add_snippet(title="Test2", code="code2", language="javascript")

        stats = self.db.get_stats()
        self.assertIn('total_snippets', stats)
        self.assertIn('languages', stats)
        self.assertIn('top_tags', stats)
        self.assertEqual(stats['total_snippets'], 2)

    def test_auto_language_detection(self):
        """测试自动语言检测"""
        test_cases = [
            ("test.py", "python"),
            ("test.js", "javascript"),
            ("test.ts", "typescript"),
            ("test.java", "java"),
            ("test.go", "go"),
            ("test.rs", "rust"),
            ("Dockerfile", "dockerfile"),
            ("unknown.xyz", None),
        ]

        for filepath, expected in test_cases:
            result = self.db._detect_language(filepath)
            self.assertEqual(result, expected, f"Failed for {filepath}")

    def test_tag_extraction(self):
        """测试标签自动提取"""
        code = """
def fetch_data():
    import requests
    response = requests.get('https://api.example.com')
    return response.json()
"""
        tags = self.db._extract_tags(code, "API Fetcher", "Fetch data from API")

        # 应该检测到这些标签
        self.assertIn('requests', tags)
        self.assertIn('api', tags)
        self.assertIn('function', tags)
        self.assertIn('import', tags)


class TestLanguageMap(unittest.TestCase):
    """测试语言映射"""

    def test_common_extensions(self):
        """测试常见扩展名"""
        self.assertEqual(LANGUAGE_MAP['.py'], 'python')
        self.assertEqual(LANGUAGE_MAP['.js'], 'javascript')
        self.assertEqual(LANGUAGE_MAP['.ts'], 'typescript')
        self.assertEqual(LANGUAGE_MAP['.java'], 'java')
        self.assertEqual(LANGUAGE_MAP['.go'], 'go')
        self.assertEqual(LANGUAGE_MAP['.rs'], 'rust')


if __name__ == '__main__':
    unittest.main()

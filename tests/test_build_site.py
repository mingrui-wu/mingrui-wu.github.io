"""Check automatic coverage of new pages and rejection of duplicate/legacy tags."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('build_site', Path(__file__).resolve().parents[1] / 'scripts/build-site.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class AnalyticsInjectionTest(unittest.TestCase):
    def test_new_page_gets_global_loader_without_changing_body(self):
        page = '<!doctype html><HTML><HEAD><title>Future project</title></HEAD><body><a href="demo/">Demo</a></body></HTML>'
        built = builder.inject_analytics(page)
        self.assertEqual(built.count(builder.LOADER), 1)
        self.assertEqual(built.replace('\n  ' + builder.LOADER, ''), page)

    def test_existing_entry_is_not_added_again(self):
        page = '<html><head>' + builder.LOADER + '</head><body>Existing project</body></html>'
        self.assertEqual(builder.inject_analytics(page), page)

    def test_duplicate_entry_fails_build(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            builder.inject_analytics('<head>' + builder.LOADER * 2 + '</head>')

    def test_old_template_tag_fails_build(self):
        with self.assertRaisesRegex(ValueError, 'page-specific'):
            builder.inject_analytics('<head><script src="https://www.googletagmanager.com/gtag/js?id=G-PYVRSFMDRL"></script></head>')


if __name__ == '__main__':
    unittest.main()

from unittest.mock import patch

import project_io
from tests.support import TemporaryCase


class ReadTests(TemporaryCase):
    def test_reads_utf8_bom_and_multiline_csv_on_unicode_path(self):
        folder = self.directory / "Входные данные"
        folder.mkdir()
        csv = folder / "данные требований.csv"
        json = folder / "данные требований.json"
        csv.write_text('id,title,description\r\n1,Требование,"первая строка\r\nвторая, строка"\r\n',
                       encoding="utf-8-sig", newline="")
        json.write_text('[{"id":1,"title":"Требование"}]', encoding="utf-8-sig")
        self.assertEqual(project_io.load_data(csv), [{"id": "1", "title": "Требование",
                                                     "description": "первая строка\r\nвторая, строка"}])
        self.assertEqual(project_io.load_data(json), [{"id": 1, "title": "Требование"}])

    def test_json_content_errors_include_filename(self):
        path = self.directory / "input.json"
        for content, problem in (("", "Expecting value"), ("{", "Expecting property"), ("[]", "nonempty"),
                                 ("null", "nonempty"), ('[{"id": 1, "id": 2}]', "Duplicate JSON field 'id'"),
                                 ("[NaN]", "Invalid JSON numeric constant")):
            path.write_text(content, encoding="utf-8")
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, rf"input\.json:.*{problem}"):
                project_io.load_data(path)

    def test_csv_content_errors_include_filename_and_row_when_applicable(self):
        path = self.directory / "input.csv"
        for content, problem in (("", "column name"), ("id,title\n", "No CSV data rows"), ("id,id\n1,2\n", "Duplicate CSV"),
                                 ("id,title\n1\n", "line 2"), ("id,title\n1,2,3\n", "line 2"),
                                 ('id,title\n1,"unterminated\n', "unexpected end of data")):
            path.write_text(content, encoding="utf-8")
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, rf"input\.csv:.*{problem}"):
                project_io.load_data(path)


class OutputTests(TemporaryCase):
    def test_lock_prevents_concurrent_writer_and_is_released_by_owner(self):
        path = self.directory / "report.json"
        lock = self.directory / ".report.json.lock"
        with project_io.reserve_outputs((path,)):
            self.assertTrue(lock.exists())
            with self.assertRaisesRegex(ValueError, "Output is locked"):
                with project_io.reserve_outputs((path,), overwrite=True):
                    self.fail("Lease was acquired twice")
            self.assertTrue(lock.exists())
        self.assertFalse(lock.exists())

    def test_abandoned_or_unknown_lock_is_not_removed_even_with_overwrite(self):
        path = self.directory / "result.json"
        lock = self.directory / ".result.json.lock"
        lock.write_text("PID 123456\n", encoding="utf-8")
        first_path = self.directory / "first.json"
        with self.assertRaisesRegex(ValueError, r"Output is locked:.*result\.json.*\.result\.json\.lock"):
            with project_io.reserve_outputs((first_path, path), overwrite=True):
                self.fail("An existing lock must block publication")
        self.assertEqual(lock.read_text(encoding="utf-8"), "PID 123456\n")
        self.assertFalse((self.directory / ".first.json.lock").exists())
        self.assertFalse(path.exists())

    def test_atomic_write_keeps_old_bytes_if_publication_fails(self):
        path = self.directory / "result.json"
        path.write_text('{"result":"old"}', encoding="utf-8")

        def check_staging(temporary, destination, overwrite):
            self.assertEqual(temporary.parent, destination.parent)
            self.assertEqual(project_io.load_data(path), {"result": "old"})
            self.assertIn('"result": "new"', temporary.read_text(encoding="utf-8"))
            self.assertTrue(overwrite)
            raise OSError("injected publication failure")

        with patch.object(project_io, "publish", side_effect=check_staging):
            with self.assertRaisesRegex(OSError, "injected publication failure"):
                project_io.write_json(path, {"result": "new"}, overwrite=True)
        self.assertEqual(project_io.load_data(path), {"result": "old"})
        self.assertEqual(list(self.directory.iterdir()), [path])
        project_io.write_json(path, {"result": "new"}, overwrite=True)
        self.assertEqual(project_io.load_data(path), {"result": "new"})

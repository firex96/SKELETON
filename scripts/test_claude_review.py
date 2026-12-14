"""로컬 입력과 판정 검증만 실행한다. Claude 호출은 없다."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("review", Path(__file__).with_name("claude-review.py"))
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class TestReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        override = patch.multiple(review, ROOT=self.root, OUT=self.root / ".claude/review-out")
        override.start()
        self.addCleanup(override.stop)
        (self.root / ".claude").mkdir()
        (self.root / ".claude/cross-review-siblings").write_text("../registered\n")
        self.folder = self.root / "plans/ing/demo"
        self.folder.mkdir(parents=True)
        self.plan = self.folder / "구현_설계.md"
        self.plan.write_text("sample")
        rules = self.root / ".codex"
        rules.mkdir()
        for name in ("design", "correctness-security"):
            (rules / ("review-" + name + ".md")).write_text("test")
        self.design = dict(mode="design", target="plans/ing/demo")
        self.code = dict(mode="code", target="plans/ing/demo", files=["a"], repo=".")
        self.a = self.root / "a"
        self.git("init", "-q")

    def git(self, *args):
        return review.git(self.root, *args)

    def commit_file(self):
        self.a.write_text("original\n")
        self.git("add", "a")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.test",
                 "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture")

    def test_design(self):
        self.assertIn(b"sample", review.snapshot(self.design)[0])
        for name in (".env", "image.png", "raw.json"):
            bad = self.folder / name
            bad.touch()
            with self.assertRaises(ValueError):
                review.snapshot(self.design)
            bad.unlink()
        self.plan.write_bytes(b"\0")
        with self.assertRaises(ValueError):
            review.snapshot(self.design)
        self.plan.write_bytes(b"a" * review.LIMIT)
        with self.assertRaises(ValueError):
            review.snapshot(self.design)

    def test_paths(self):
        for name in ("/etc/hosts", "foo/../bar", ".env", ".git/index", ".claude/settings.local.json",
                     ".github/workflows/.local.yml", "secret.pem", "a\nb", "a//b"):
            with self.assertRaises(ValueError):
                review.check_path(self.root, name, True)
        review.check_path(self.root, ".github/workflows/ci.yml", True)
        with self.assertRaisesRegex(ValueError, "미등록"):
            review.repo("../bad")
        (self.folder / "linked.md").symlink_to(self.plan)
        with self.assertRaises(ValueError):
            review.snapshot(self.design)

    def test_verdict(self):
        status = "### REVIEW STATUS: COMPLETE\n"
        ok = "VERDICT: PASS"
        self.assertEqual(review.verdict("code", status + ok + "\n\n"), 0)
        self.assertEqual(review.verdict("design", status[4:] + "DECISION: Request Changes"), 1)
        for text in ("", ok, status, status + ok + "\nextra", status * 2 + ok,
                     status + "VERDICT: FAIL\n" + ok, "REVIEW STATUS: INCOMPLETE\n" + ok,
                     status + "DECISION: Approve"):
            with self.assertRaises(ValueError):
                review.verdict("code", text)

    def test_unborn(self):
        self.a.write_text("new")
        self.assertEqual(review.snapshot(self.code)[1]["head"], "UNBORN")
        self.git("add", "a")
        self.assertIn(b"new", review.snapshot(self.code)[0])

    def test_changes(self):
        self.commit_file()
        with self.assertRaises(ValueError):
            review.snapshot(self.code)
        self.a.write_text("changed\n")
        self.assertIn(b"+changed", review.snapshot(self.code)[0])
        self.git("add", "a")
        self.assertIn(b"+changed", review.snapshot(self.code)[0])
        self.a.write_text("mixed")
        with self.assertRaises(ValueError):
            review.snapshot(self.code)
        self.git("restore", "--staged", "a")
        self.a.unlink()
        self.assertEqual(review.snapshot(self.code)[1]["files"]["a"], "DELETED")

    def test_cached_delete_ignores_local_copy(self):
        self.commit_file()
        (self.root / ".gitignore").write_text("a\n")
        self.git("rm", "--cached", "a")
        self.a.write_text("ignored local value")
        prompt, rec = review.snapshot(self.code)
        self.assertNotIn(b"ignored local value", prompt)
        self.assertEqual(rec["files"]["a"], "DELETED")
        self.assertIn(b"-original", prompt)
        self.assertEqual(rec["scope"], "PARTIAL_SCOPE")

    def test_private_key(self):
        self.commit_file()
        self.a.write_text("PRIVATE KEY-----")
        review.snapshot(self.code)
        self.a.write_text("-----BEGIN " + "RSA PRIVATE KEY-----")
        with self.assertRaises(ValueError):
            review.snapshot(self.code)

    def test_cross_run_change(self):
        self.a.write_text("first")
        (self.root / "b").write_text("second")
        records = {}
        for i, name in enumerate(["a", "b"]):
            _, record = review.snapshot(dict(self.code, files=[name]))
            answer = "REVIEW STATUS: COMPLETE\nVERDICT: PASS"
            record.update(status="APPROVE", result=review.sha(answer.encode()))
            records["claude-" + name] = record
            if i == 0:
                self.a.write_text("modified")
        with patch.object(review, "read", side_effect=review.read) as reader:
            original = reader.side_effect
            def load(path):
                if path.name == "status.json":
                    return review.json.dumps(records[path.parent.name])
                if path.name == "review.md":
                    return answer
                return original(path)
            reader.side_effect = load
            with self.assertRaisesRegex(ValueError, "내용 변경"):
                review.verify(list(records), [])
            self.a.write_text("first")
            others = review.changes(self.root)[0] - {"a", "b"}
            review.verify(list(records), list(others))
            with self.assertRaisesRegex(ValueError, "누락"):
                review.verify(["claude-a"], list(others))

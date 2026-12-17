import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import rbxstack as kit
from studio.templates.project.scripts import private_publish as cloud


class Toolkit(unittest.TestCase):
    def test_catalog(self):
        names = kit.skills()
        self.assertEqual(len(names), 20)
        for name, path in names.items():
            meta = (path / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
            self.assertIn(f"name: {name}\n", meta)
            self.assertIn("description:", meta)

    def test_bootstrap(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            game = root / "My Game"
            with patch.dict("os.environ", {"RBXSTACK_ROOT": str(root / "workspaces")}):
                kit.scaffold(game)
                self.assertTrue(kit.load(game).meta.is_dir())
            self.assertEqual(json.loads((game / "default.project.json").read_text())["name"], "My Game")
            self.assertTrue((game / ".github/workflows/deploy.yml").is_file())
            with self.assertRaises(ValueError):
                kit.scaffold(game)
            kit.install(root, ["review"])
            with self.assertRaises(ValueError):
                kit.install(root, ["studio", "review"])
            self.assertFalse((root / "studio").exists())

    def test_review(self):
        sha = "a" * 40
        good = dict(revision=sha, reviewer="QA", decision="approved", blockers=[],
                    checks=[dict(criterion="render", result="pass", evidence="capture.png")])
        kit.check_review(good, sha, "dev")
        for change in [dict(revision="b"*40), dict(reviewer=" Dev "), dict(blockers=["bug"]),
                       dict(decision="pending"), dict(checks=[]), dict(checks=[{}])]:
            with self.assertRaises(ValueError):
                kit.check_review({**good, **change}, sha, "dev")


class Deployment(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.artifact = self.path / "build.rbxl"
        self.data = b"<roblox!candidate"
        self.artifact.write_bytes(self.data)
        self.remote = b"<roblox!previous"
        self.target = "universes/1/places/2"
        self.visibility = "PRIVATE"
        self.writes = []
        mock = patch.object(cloud, "fetch", self.fetch)
        mock.start()
        self.addCleanup(mock.stop)

    def fetch(self, path, body=None):
        if body:
            self.writes.append(body)
            return b'{"versionNumber":3}'
        if path == "/cloud/v2/universes/1":
            return json.dumps(dict(path="universes/1", visibility=self.visibility, rootPlace=self.target))
        if path == "/cloud/v2/universes/1/places/2":
            return json.dumps(dict(path=self.target))
        if path.endswith("/version/3"):
            return self.data
        self.assertEqual(path, "/asset-delivery-api/v1/assetId/2")
        return self.remote

    def publish(self):
        cloud.deploy("1", "2", self.path, self.artifact, cloud.digest(self.artifact.read_bytes()))

    def test_backup_and_publish(self):
        cloud.deploy("1", "2", self.path)
        self.publish()
        self.assertEqual(self.writes, [self.data])
        self.assertEqual((self.path / "1-2.rbxl").read_bytes(), self.remote)

    def test_fail_closed(self):
        cloud.deploy("1", "2", self.path)
        with self.assertRaises(FileExistsError):
            cloud.deploy("1", "2", self.path)
        with self.assertRaises(ValueError):
            cloud.deploy("1", "2", self.path, self.artifact, "wrong")
        self.visibility = "PUBLIC"
        with self.assertRaises(ValueError):
            self.publish()
        self.visibility = "PRIVATE"
        self.remote += b"changed"
        with self.assertRaises(ValueError):
            self.publish()
        self.target = "universes/1/places/4"
        with self.assertRaises(ValueError):
            self.publish()
        self.assertFalse(self.writes)

    def test_mismatch_after_write(self):
        cloud.deploy("1", "2", self.path)
        self.data += b"different"
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(len(self.writes), 1)

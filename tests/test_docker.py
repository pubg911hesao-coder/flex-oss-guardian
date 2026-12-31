import unittest

from tests import ids


class ContainerRecipes(unittest.TestCase):
    def test_image_selection(self):
        for tag in ("", ":latest"):
            self.assertEqual(ids("Dockerfile", "FROM localhost:5000/org/base" + tag), ["CTR001"])
        for ref in ("scratch", "python:3.13", "thing@sha256:abc", "$BASE"):
            self.assertEqual(ids("Containerfile", "FROM " + ref), [])

    def test_multiple_stages(self):
        script = "FROM --platform=linux/amd64 app:1 AS base\nUSER root\nFROM base\nUSER 1000"
        self.assertFalse(ids("prod.Dockerfile", script))

    def test_explicit_root(self):
        for user in ("root", "0", "root:group", "0:0"):
            self.assertEqual(ids("Dockerfile.prod", "USER " + user), ["CTR002"])
        self.assertFalse(ids("Dockerfile", "USER root\nUSER service"))

    def test_arg_and_env(self):
        self.assertEqual(
            ids("Dockerfile", "ARG BOT_TOKEN\nENV CLIENT_SECRET\nENV PATH=/bin APP_KEY=demo"),
            ["CTR003", "CTR003"],
        )
        self.assertEqual(ids("Dockerfile", "ENV NAME=a API_KEY="), ["CTR003"])

    def test_ignored_and_partial_lines(self):
        self.assertFalse(ids("notes.txt", "FROM python"))
        self.assertFalse(ids("Dockerfile", "#\nFROM --platform=test\nRUN true\n"))

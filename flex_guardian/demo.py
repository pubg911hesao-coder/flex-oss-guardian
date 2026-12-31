"""A deterministic, in-memory example. Does not write sample secrets to disk."""

import secrets

from .config import Policy
from .engine import inspect_documents
from .model import Document, Report

DEFAULT_POLICY = Policy(fail_on="never")


def demo(policy: Policy = DEFAULT_POLICY) -> Report:
    samples = [
        Document("bot.py", 'import os\n\nbot_token = os.getenv("BOT_TOKEN")\nprint(bot_token)\n'),
        Document(".env.example", "ADMIN_ID=\n"),
        Document("requirements.txt", "python-dotenv>=1.0\n"),
        Document(".github/workflows/test.yml", "steps:\n  - uses: actions/checkout@v6\n"),
        Document("Dockerfile", "FROM python:latest\nUSER 1001\n"),
    ]
    return inspect_documents(samples, policy, Report(mode="demo"), secrets.token_bytes(32)).report

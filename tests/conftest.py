"""
Shared test setup.

run.py connects to Google Sheets as soon as it is imported (it reads
creds.json and opens the "student-data" spreadsheet at the top of the file).
To keep the tests offline - no creds.json, no network - we replace the two
Google libraries it uses with fake (mock) objects *before* importing it.
"""
import builtins
import sys
from unittest.mock import MagicMock

import pytest

sys.modules["gspread"] = MagicMock()
sys.modules["google.oauth2.service_account"] = MagicMock()

import run  # noqa: E402  (must come after the fakes above)


class OutOfAnswers(Exception):
    """The program asked for more input than the test provided."""


@pytest.fixture
def answers(monkeypatch):
    """
    Replace input() with a list of prepared answers.

    Usage: answers("Anna", "Smith", "1", "50", "60")
    Returns the list of prompts the program showed, so tests can check them.
    If the program asks for more input than given, OutOfAnswers is raised
    instead of the test hanging forever.
    """
    def feed(*values):
        queue = list(values)
        prompts = []

        def fake_input(prompt=""):
            prompts.append(prompt)
            if not queue:
                raise OutOfAnswers(f"No answer left for prompt: {prompt!r}")
            return queue.pop(0)

        monkeypatch.setattr(builtins, "input", fake_input)
        return prompts

    return feed


@pytest.fixture
def sheet(monkeypatch):
    """A fresh fake spreadsheet for each test."""
    fake_sheet = MagicMock()
    monkeypatch.setattr(run, "SHEET", fake_sheet)
    return fake_sheet

"""Every relative link in the Markdown documents points at a file or folder that exists."""
import glob
import os
import re

import pytest
from conftest import ROOT

DOCS = sorted(glob.glob(os.path.join(ROOT, "*.md")) + glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True)
              + glob.glob(os.path.join(ROOT, "benchmark", "**", "*.md"), recursive=True))
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def links(path):
    text = re.sub(r"```.*?```", "", open(path, encoding="utf-8").read(), flags=re.S)
    for target in LINK.findall(text):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        yield target.split("#")[0]


@pytest.mark.parametrize("path", DOCS, ids=lambda p: os.path.relpath(p, ROOT))
def test_relative_links_exist(path):
    missing = [t for t in links(path) if t and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), t)))]
    assert not missing, missing

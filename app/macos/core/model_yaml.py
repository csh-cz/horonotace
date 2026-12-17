"""Locate the shared model reader in the repository or the app bundle."""
import os
import sys


def find_root():
    # Both the helper and the standalone editing experiment need the same tools.
    here = os.path.dirname(os.path.abspath(__file__))
    for root in (os.path.dirname(here), os.path.abspath(os.path.join(here, "../../.."))):
        if os.path.isfile(os.path.join(root, "tools", "yaml_merge.py")):
            return root
    raise ImportError("Horonotace tools/ not found")


ROOT = find_root()
sys.path.insert(0, os.path.join(ROOT, "tools"))
from yaml_merge import load_model  # noqa: E402, F401

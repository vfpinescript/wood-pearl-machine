import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def cfg():
    from common.config import charger
    return charger()


@pytest.fixture(scope="session")
def ligne(cfg):
    from assembly import Ligne
    return Ligne(cfg)

"""Smoke tests verifying the dealproof package skeleton imports cleanly."""

import importlib
import unittest

MODULES = [
    "dealproof",
    "dealproof.schemas",
    "dealproof.adapters",
    "dealproof.storage",
    "dealproof.preprocessing",
    "dealproof.extraction",
    "dealproof.retrieval",
    "dealproof.features",
    "dealproof.alignment",
    "dealproof.graph",
    "dealproof.state",
    "dealproof.api",
    "dealproof.evaluation",
]


class TestSkeletonImports(unittest.TestCase):
    def test_all_modules_importable(self) -> None:
        for mod_name in MODULES:
            mod = importlib.import_module(mod_name)
            self.assertIsNotNone(mod)


if __name__ == "__main__":
    unittest.main()

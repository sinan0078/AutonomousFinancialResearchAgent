import tempfile
import unittest

from memory.vector_store import LocalVectorStore


class MemoryTests(unittest.TestCase):
    def test_local_vector_store_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = LocalVectorStore(tmp)
            store.store("Microsoft cloud revenue growth and Azure margin expansion", {"ticker": "MSFT"})
            result = store.search("Azure revenue")
            self.assertEqual(len(result["matches"]), 1)


if __name__ == "__main__":
    unittest.main()


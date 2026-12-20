import unittest
from src.parser import extract_procurement_data

class TestParser(unittest.TestCase):
    def test_extract_procurement_data_fields(self):
        sample_row = {
            "identifier": "https://doi.org/10.60966/ujna8y43",
            "title": "Test Contract Title",
            "temporal_start": "2020-01-01"
        }
        
        expected = {
            "id": "https://doi.org/10.60966/ujna8y43",
            "title": "Test Contract Title",
            "start_date": "2020-01-01"
        }
        
        self.assertEqual(extract_procurement_data(sample_row), expected)

if __name__ == '__main__':
    unittest.main()

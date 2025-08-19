# mock_mapping.py
"""
Module for handling CSV mapping file operations
"""

import csv
import json
import os
from typing import Dict, Optional


class MockMapping:
    """Handles loading and managing URL to mock file mappings"""

    def __init__(self, csv_path: str, mock_files_dir: str):
        self.csv_path = csv_path
        self.mock_files_dir = mock_files_dir
        self.url_mapping: Dict[str, str] = {}

    def load_mapping(self) -> bool:
        """
        Load URL to mock file mapping from CSV
        Returns True if successful, False otherwise
        """
        self.url_mapping = {}

        if not os.path.exists(self.csv_path):
            return False

        try:
            with open(self.csv_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                # Validate required columns
                if 'url_path' not in reader.fieldnames or 'response_file' not in reader.fieldnames:
                    raise ValueError("CSV must contain 'url_path' and 'response_file' columns")

                for row in reader:
                    url_path = row['url_path'].strip()
                    response_file = row['response_file'].strip()

                    if url_path and response_file:
                        self.url_mapping[url_path] = response_file

            return True

        except Exception:
            return False

    def get_mock_file(self, url_path: str) -> Optional[str]:
        """Get the mock file name for a given URL path"""
        return self.url_mapping.get(url_path)

    def load_mock_content(self, response_file: str) -> Optional[str]:
        """Load and validate mock response content from file"""
        file_path = os.path.join(self.mock_files_dir, response_file)

        if not os.path.exists(file_path):
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Validate JSON
            json.loads(content)
            return content

        except (json.JSONDecodeError, IOError):
            return None

    def get_mapping_count(self) -> int:
        """Get the number of loaded mappings"""
        return len(self.url_mapping)

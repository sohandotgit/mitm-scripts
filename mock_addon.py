# mock_addon.py
"""
mitmproxy addon for mocking API responses based on CSV mapping

Usage:
    mitmdump -s mock_addon.py
    mitmdump -s mock_addon.py --set mock_csv_path=custom.csv --set mock_files_dir=responses
"""

from urllib.parse import urlparse
from mitmproxy import http, ctx
from mock_mapping import MockMapping


class APIMockAddon:
    def __init__(self):
        self.mock_mapping = None
        self.csv_path = "api_mocks.csv"
        self.mock_files_dir = "mock_responses"

    def load(self, loader):
        """Called when the addon is loaded"""
        loader.add_option(
            name="mock_csv_path",
            typespec=str,
            default=self.csv_path,
            help="Path to the CSV file containing URL to mock file mappings"
        )
        loader.add_option(
            name="mock_files_dir",
            typespec=str,
            default=self.mock_files_dir,
            help="Directory containing mock response files"
        )

    def configure(self, updates):
        """Called when configuration is updated"""
        if "mock_csv_path" in updates:
            self.csv_path = ctx.options.mock_csv_path
        if "mock_files_dir" in updates:
            self.mock_files_dir = ctx.options.mock_files_dir

        # Initialize and load the mapping
        self._initialize_mapping()

    def _initialize_mapping(self):
        """Initialize the mock mapping and load CSV data"""
        self.mock_mapping = MockMapping(self.csv_path, self.mock_files_dir)

        if self.mock_mapping.load_mapping():
            count = self.mock_mapping.get_mapping_count()
            ctx.log.info(f"Loaded {count} URL mappings from {self.csv_path}")
        else:
            ctx.log.warn(f"Failed to load CSV mapping from {self.csv_path}")

    def response(self, flow: http.HTTPFlow) -> None:

        if not self.mock_mapping:
            return

        # Extract the path from the request URL
        parsed_url = urlparse(flow.request.pretty_url)
        request_path = parsed_url.path

        # Check if this path has a mock response
        mock_file = self.mock_mapping.get_mock_file(request_path)
        if not mock_file:
            return

        # Load the mock content
        mock_content = self.mock_mapping.load_mock_content(mock_file)
        if not mock_content:
            ctx.log.error(f"Failed to load mock content from {mock_file} for {request_path}")
            return

        ctx.log.info(f"Mocking response for {request_path} with {mock_file}")

        # Create mock response
        flow.response.content = mock_content.encode('utf-8')

# Create addon instance
addons = [APIMockAddon()]

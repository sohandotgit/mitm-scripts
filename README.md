# mitmproxy API Mock Addon

A flexible mitmproxy addon that intercepts HTTP API requests and returns mock responses based on a CSV mapping file. Perfect for API testing, development, and integration testing scenarios.

## Quick Start

### 1. Setup Files

Run the setup script to create example files:

```bash
python setup_example.py
```

This creates:
- `api_mocks.csv` - URL mapping configuration
- `mock_responses/` - Directory with sample JSON mock files

### 2. Start the Proxy

```bash
mitmproxy -s mock_addon.py
```

### 3. Configure Your Application

Point your application to use the mitmproxy as HTTP proxy.

## File Structure

```
your-project/
├── mock_addon.py           # Main mitmproxy addon
├── mock_mapping.py         # CSV and file handling logic
├── setup_example.py        # Helper script for examples
├── api_mocks.csv          # URL-to-file mapping (created by setup)
└── mock_responses/        # Mock JSON files directory
    ├── mock_user.json
    ├── mock_orders.json
    └── ...
```

## Importing from a HAR File

Already have a HAR capture (from Chrome DevTools, Charles, etc.)? Generate the CSV mapping and response files automatically:

```bash
python import_har.py capture.har
```

This creates:
- `har_mocks.csv` - URL mapping generated from the HAR
- `har_responses/` - JSON response bodies extracted from the HAR

Only entries with valid JSON response bodies are imported; other content types (HTML, JS, images, etc.) are skipped. If the same URL path appears multiple times, the last occurrence wins.

Custom paths:

```bash
python import_har.py capture.har --output-dir responses --csv-path api_mocks.csv
```

Then run the proxy against the generated files:

```bash
mitmproxy -s mock_addon.py --set mock_csv_path=har_mocks.csv --set mock_files_dir=har_responses
```

## Configuration

### CSV Mapping File

Create a CSV file with two columns:

| url_path | response_file |
|----------|---------------|
| `/api/user` | `mock_user.json` |
| `/api/orders` | `mock_orders.json` |
| `/api/products/123` | `mock_product_123.json` |

**CSV Format:**
```csv
url_path,response_file
/api/user,mock_user.json
/api/orders,mock_orders.json
/api/products/123,mock_product_123.json
```

### Mock Response Files

Create JSON files in the mock responses directory:

**Example: `mock_responses/mock_user.json`**
```json
{
  "id": 123,
  "name": "John Doe",
  "email": "john.doe@example.com",
  "role": "admin"
}
```

## Usage Examples

### Basic Usage

```bash
# Use default paths (api_mocks.csv, mock_responses/)
mitmproxy -s mock_addon.py
```

### Custom Paths

```bash
# Specify custom CSV and mock files directory
mitmproxy -s mock_addon.py \
  --set mock_csv_path=config/my_mocks.csv \
  --set mock_files_dir=responses
```

## Advanced Configuration

### Environment-Specific Mocks

Create different CSV files for different environments:

```bash
# Development
mitmproxy -s mock_addon.py --set mock_csv_path=dev_mocks.csv

# Testing
mitmproxy -s mock_addon.py --set mock_csv_path=test_mocks.csv

# Staging
mitmproxy -s mock_addon.py --set mock_csv_path=staging_mocks.csv
```

### Dynamic Response Content

Mock files can contain dynamic-looking data:

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "request_id": "req_abc123",
  "data": {
    "users": [
      {"id": 1, "name": "Alice"},
      {"id": 2, "name": "Bob"}
    ]
  }
}
```

## API Reference

### MockMapping Class

| Method | Description |
|--------|-------------|
| `load_mapping()` | Load URL mappings from CSV file |
| `get_mock_file(url_path)` | Get mock filename for URL path |
| `load_mock_content(filename)` | Load and validate JSON content |
| `get_mapping_count()` | Get number of loaded mappings |

### Command Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--set mock_csv_path=PATH` | `api_mocks.csv` | Path to CSV mapping file |
| `--set mock_files_dir=DIR` | `mock_responses` | Directory for mock files |

### Testing Your Setup

1. Start the addon: `mitmproxy -s mock_addon.py`
2. Test with curl:
```bash
curl -x localhost:8080 http://api.example.com/api/user
```
3. Check the logs for "Mocking response for..." messages

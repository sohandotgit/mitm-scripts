# import_har.py
"""
Import a HAR file into a mock_addon.py-compatible CSV mapping + response directory.

Usage:
    python import_har.py capture.har
    python import_har.py capture.har --output-dir har_responses --csv-path har_mocks.csv
"""

import argparse
import base64
import csv
import json
import os
import re
from urllib.parse import urlparse


def sanitize_filename(url_path: str) -> str:
    """Turn a URL path into a filesystem-safe JSON filename"""
    name = url_path.strip("/") or "root"
    name = re.sub(r"[^a-zA-Z0-9._-]+", "_", name)
    return f"{name}.json"


def extract_json_body(content: dict) -> str | None:
    """Return the response body text if it's valid JSON, else None"""
    text = content.get("text")
    if text is None:
        return None

    if content.get("encoding") == "base64":
        try:
            text = base64.b64decode(text).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            return None

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return None

    return json.dumps(parsed, indent=2)


def import_har(har_path: str, output_dir: str, csv_path: str) -> int:
    """Parse HAR file, write mock response files and CSV mapping. Returns entry count."""
    with open(har_path, "r", encoding="utf-8") as f:
        har = json.load(f)

    entries = har.get("log", {}).get("entries", [])

    os.makedirs(output_dir, exist_ok=True)

    mapping: dict[str, str] = {}

    for entry in entries:
        request = entry.get("request", {})
        response = entry.get("response", {})
        url = request.get("url")
        if not url:
            continue

        body = extract_json_body(response.get("content", {}))
        if body is None:
            continue

        url_path = urlparse(url).path
        if not url_path:
            continue

        filename = sanitize_filename(url_path)
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            f.write(body)

        mapping[url_path] = filename

    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["url_path", "response_file"])
        writer.writeheader()
        for url_path, filename in mapping.items():
            writer.writerow({"url_path": url_path, "response_file": filename})

    return len(mapping)


def main():
    parser = argparse.ArgumentParser(description="Import a HAR file into mock_addon.py format")
    parser.add_argument("har_file", help="Path to the .har file to import")
    parser.add_argument("--output-dir", default="har_responses", help="Directory to write mock JSON response files (default: har_responses)")
    parser.add_argument("--csv-path", default="har_mocks.csv", help="Path to write the URL mapping CSV (default: har_mocks.csv)")
    args = parser.parse_args()

    count = import_har(args.har_file, args.output_dir, args.csv_path)

    print(f"Imported {count} JSON responses from {args.har_file}")
    print(f"- {args.csv_path}")
    print(f"- {args.output_dir}/")


if __name__ == "__main__":
    main()

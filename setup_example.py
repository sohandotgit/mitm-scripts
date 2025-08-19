# setup_example.py
"""
Example setup script to create sample CSV and mock files

Run this script to create example files for testing:
    python setup_example.py
"""

import os
import csv
import json


def create_example_files():
    """Create example CSV mapping and mock response files"""

    # Create mock responses directory
    os.makedirs("mock_responses", exist_ok=True)

    # Create example CSV mapping
    csv_data = [
        {"url_path": "/api/user", "response_file": "mock_user.json"},
        {"url_path": "/api/orders", "response_file": "mock_orders.json"},
        {"url_path": "/api/products/123", "response_file": "mock_product_123.json"},
        {"url_path": "/api/status", "response_file": "mock_status.json"}
    ]

    with open("api_mocks.csv", 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=['url_path', 'response_file'])
        writer.writeheader()
        writer.writerows(csv_data)

    # Create example mock response files
    mock_responses = {
        "mock_user.json": {
            "id": 123,
            "name": "John Doe",
            "email": "john.doe@example.com",
            "role": "admin",
            "created_at": "2024-01-15T10:30:00Z"
        },
        "mock_orders.json": {
            "orders": [
                {"id": 1, "product": "Widget A", "quantity": 2, "price": 29.99},
                {"id": 2, "product": "Widget B", "quantity": 1, "price": 15.50}
            ],
            "total_orders": 2,
            "total_amount": 75.48
        },
        "mock_product_123.json": {
            "id": 123,
            "name": "Premium Widget",
            "description": "High-quality widget for all your needs",
            "price": 49.99,
            "in_stock": True,
            "categories": ["electronics", "gadgets"]
        },
        "mock_status.json": {
            "status": "healthy",
            "version": "1.2.3",
            "uptime": "72h 15m",
            "database": "connected",
            "cache": "operational"
        }
    }

    for filename, data in mock_responses.items():
        file_path = os.path.join("mock_responses", filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    print("Example files created successfully!")
    print("Files created:")
    print("- api_mocks.csv")
    print("- mock_responses/")
    for filename in mock_responses.keys():
        print(f"  - {filename}")


if __name__ == "__main__":
    create_example_files()

#!/usr/bin/env python3
"""
Example script demonstrating CSV MCP server with absolute file paths.
This script shows how to create, read, and manipulate CSV files anywhere in the filesystem.
"""

import asyncio
import os
import tempfile
from pathlib import Path
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from csv_mcp_server.server import csv_manager

def demo_absolute_paths():
    """Demonstrate working with absolute file paths."""
    print("=== CSV MCP Server - Absolute Path Demo ===\n")
    
    # Create a temporary directory for demonstration
    temp_dir = Path(tempfile.mkdtemp(prefix="csv_mcp_demo_"))
    print(f"Created temporary directory: {temp_dir}")
    
    # Example 1: Create a CSV file at an absolute path
    print("\n1. Creating CSV file at absolute path...")
    csv_path = temp_dir / "sales_data.csv"
    absolute_path = str(csv_path.absolute())
    
    try:
        result = csv_manager.create_csv(
            absolute_path,
            headers=["Date", "Product", "Sales", "Region"],
            data=[
                ["2024-01-01", "Laptop", 1200, "North"],
                ["2024-01-02", "Mouse", 25, "South"],
                ["2024-01-03", "Keyboard", 80, "East"]
            ]
        )
        
        if result["success"]:
            print(f"✓ Created CSV file at: {result['filepath']}")
            print(f"  Rows created: {result['rows_created']}")
        else:
            print(f"✗ Failed to create CSV: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"✗ Exception creating CSV: {e}")
    
    # Example 2: Get path information
    print("\n2. Getting path information...")
    try:
        path_info = csv_manager.get_absolute_path_info(absolute_path)
        if path_info["success"]:
            print(f"✓ Path analysis:")
            print(f"  Original path: {path_info['original_path']}")
            print(f"  Is absolute: {path_info['is_absolute']}")
            print(f"  Resolved path: {path_info['resolved_path']}")
            print(f"  Parent directory: {path_info['parent_directory']}")
            print(f"  File exists: {path_info['file_exists']}")
            print(f"  Path is safe: {path_info['path_valid']}")
        else:
            print(f"✗ Failed to get path info: {path_info.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"✗ Exception getting path info: {e}")
    
    # Example 3: Read the CSV file
    print("\n3. Reading CSV file...")
    try:
        read_result = csv_manager.read_csv(absolute_path)
        if read_result["success"]:
            print(f"✓ Read CSV file successfully")
            print(f"  Total rows: {read_result['total_rows']}")
            print(f"  Columns: {', '.join(read_result['columns'])}")
            print(f"  First row: {read_result['data'][0] if read_result['data'] else 'No data'}")
        else:
            print(f"✗ Failed to read CSV: {read_result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"✗ Exception reading CSV: {e}")
    
    # Example 4: Add a new row
    print("\n4. Adding a new row...")
    try:
        add_result = csv_manager.add_row(absolute_path, {
            "Date": "2024-01-04",
            "Product": "Monitor",
            "Sales": 300,
            "Region": "West"
        })
        
        if add_result["success"]:
            print(f"✓ Added new row successfully")
            print(f"  New total rows: {add_result['new_total_rows']}")
        else:
            print(f"✗ Failed to add row: {add_result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"✗ Exception adding row: {e}")
    
    # Example 5: Get file statistics
    print("\n5. Getting file statistics...")
    try:
        stats_result = csv_manager.get_statistics(absolute_path)
        if stats_result["success"]:
            print(f"✓ File statistics:")
            print(f"  Numeric columns: {', '.join(stats_result.get('numeric_columns', []))}")
            if stats_result.get('statistics'):
                for col, stats in stats_result['statistics'].items():
                    print(f"  {col}: mean={stats.get('mean', 'N/A'):.2f}, max={stats.get('max', 'N/A')}")
        else:
            print(f"✗ Failed to get statistics: {stats_result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"✗ Exception getting statistics: {e}")
    
    # Example 6: Demonstrate path validation
    print("\n6. Testing path validation...")
    test_paths = [
        str(temp_dir / "test.csv"),  # Safe absolute path
        "C:/Windows/System32/test.csv",  # Unsafe system path
        "relative_file.csv",  # Relative path
        "/etc/passwd"  # Unsafe Unix system path
    ]
    
    for test_path in test_paths:
        try:
            path_info = csv_manager.get_absolute_path_info(test_path)
            if path_info["success"]:
                status = "✓" if path_info['path_valid'] else "✗"
                print(f"  {status} {test_path}: {'Safe' if path_info['path_valid'] else 'Unsafe'}")
            else:
                print(f"  ? {test_path}: Error - {path_info.get('error', 'Unknown')}")
        except Exception as e:
            print(f"  ? {test_path}: Exception - {e}")
    
    # Cleanup
    print(f"\n7. Cleaning up temporary files...")
    try:
        if csv_path.exists():
            csv_path.unlink()
            print(f"✓ Deleted temporary CSV file")
        
        if temp_dir.exists():
            import shutil
            shutil.rmtree(temp_dir)
            print(f"✓ Deleted temporary directory")
    except Exception as e:
        print(f"✗ Error during cleanup: {e}")
    
    print("\n=== Demo completed ===")

if __name__ == "__main__":
    demo_absolute_paths()

"""
Test suite for CSV MCP Server.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import json

from csv_mcp_server.csv_manager import CSVManager


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_path = tempfile.mkdtemp()
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def csv_manager(temp_dir):
    """Create a CSV manager instance for testing."""
    return CSVManager(storage_path=temp_dir, max_file_size_mb=1, backup_enabled=True)


@pytest.fixture
def sample_data():
    """Sample data for testing."""
    return {
        "headers": ["name", "age", "city"],
        "data": [
            ["Alice", 25, "New York"],
            ["Bob", 30, "Los Angeles"],
            ["Charlie", 35, "Chicago"]
        ]
    }


class TestCSVManager:
    """Test cases for CSVManager class."""
    
    def test_create_csv(self, csv_manager, sample_data):
        """Test CSV file creation."""
        result = csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        
        assert result["success"] is True
        assert result["filename"] == "test"
        assert result["rows_created"] == 3
        assert result["columns"] == sample_data["headers"]
        
        # Verify file exists
        file_path = Path(csv_manager.storage_path) / "test.csv"
        assert file_path.exists()
    
    def test_create_csv_duplicate(self, csv_manager, sample_data):
        """Test creating duplicate CSV file fails."""
        csv_manager.create_csv("test", sample_data["headers"])
        
        with pytest.raises(FileExistsError):
            csv_manager.create_csv("test", sample_data["headers"])
    
    def test_read_csv(self, csv_manager, sample_data):
        """Test reading CSV file."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.read_csv("test")
        
        assert result["success"] is True
        assert result["filename"] == "test"
        assert len(result["data"]) == 3
        assert result["columns"] == sample_data["headers"]
        assert result["shape"] == (3, 3)
    
    def test_read_csv_with_limit(self, csv_manager, sample_data):
        """Test reading CSV file with row limit."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.read_csv("test", limit=2)
        
        assert result["success"] is True
        assert len(result["data"]) == 2
    
    def test_read_csv_not_found(self, csv_manager):
        """Test reading non-existent CSV file."""
        with pytest.raises(FileNotFoundError):
            csv_manager.read_csv("nonexistent")
    
    def test_update_csv(self, csv_manager, sample_data):
        """Test updating CSV cell."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.update_csv("test", 0, "age", 26)
        
        assert result["success"] is True
        assert result["old_value"] == 25
        assert result["new_value"] == 26
        
        # Verify update
        read_result = csv_manager.read_csv("test")
        assert read_result["data"][0]["age"] == 26
    
    def test_update_csv_invalid_row(self, csv_manager, sample_data):
        """Test updating invalid row index."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        
        with pytest.raises(IndexError):
            csv_manager.update_csv("test", 10, "age", 26)
    
    def test_update_csv_invalid_column(self, csv_manager, sample_data):
        """Test updating invalid column."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        
        with pytest.raises(ValueError):
            csv_manager.update_csv("test", 0, "invalid_column", 26)
    
    def test_add_row(self, csv_manager, sample_data):
        """Test adding new row."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        new_row = {"name": "David", "age": 28, "city": "Miami"}
        result = csv_manager.add_row("test", new_row)
        
        assert result["success"] is True
        assert result["new_total_rows"] == 4
        
        # Verify addition
        read_result = csv_manager.read_csv("test")
        assert len(read_result["data"]) == 4
        assert read_result["data"][-1]["name"] == "David"
    
    def test_remove_row(self, csv_manager, sample_data):
        """Test removing row."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.remove_row("test", 1)
        
        assert result["success"] is True
        assert result["removed_row"]["name"] == "Bob"
        assert result["new_total_rows"] == 2
        
        # Verify removal
        read_result = csv_manager.read_csv("test")
        assert len(read_result["data"]) == 2
        names = [row["name"] for row in read_result["data"]]
        assert "Bob" not in names
    
    def test_get_info(self, csv_manager, sample_data):
        """Test getting file information."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.get_info("test")
        
        assert result["success"] is True
        assert result["filename"] == "test"
        assert result["rows"] == 3
        assert result["columns"] == 3
        assert result["column_names"] == sample_data["headers"]
        assert "size_bytes" in result
        assert "modified_time" in result
    
    def test_get_statistics(self, csv_manager):
        """Test getting statistics."""
        headers = ["name", "age", "salary"]
        data = [
            ["Alice", 25, 50000],
            ["Bob", 30, 60000],
            ["Charlie", 35, 70000]
        ]
        csv_manager.create_csv("test", headers, data)
        result = csv_manager.get_statistics("test")
        
        assert result["success"] is True
        assert "statistics" in result
        assert "age" in result["statistics"]
        assert "salary" in result["statistics"]
        assert result["numeric_columns"] == ["age", "salary"]
    
    def test_get_statistics_no_numeric(self, csv_manager):
        """Test statistics with no numeric columns."""
        headers = ["name", "city", "country"]
        data = [["Alice", "NYC", "USA"], ["Bob", "LA", "USA"]]
        csv_manager.create_csv("test", headers, data)
        result = csv_manager.get_statistics("test")
        
        assert result["success"] is True
        assert result["message"] == "No numeric columns found"
        assert result["statistics"] == {}
    
    def test_filter_data_simple(self, csv_manager, sample_data):
        """Test simple data filtering."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.filter_data("test", {"city": "New York"})
        
        assert result["success"] is True
        assert result["filtered_rows"] == 1
        assert result["filtered_data"][0]["name"] == "Alice"
    
    def test_filter_data_complex(self, csv_manager):
        """Test complex data filtering."""
        headers = ["name", "age", "salary"]
        data = [
            ["Alice", 25, 50000],
            ["Bob", 30, 60000],
            ["Charlie", 35, 70000]
        ]
        csv_manager.create_csv("test", headers, data)
        result = csv_manager.filter_data("test", {"age": {"gt": 25, "lt": 35}})
        
        assert result["success"] is True
        assert result["filtered_rows"] == 1
        assert result["filtered_data"][0]["name"] == "Bob"
    
    def test_sort_data(self, csv_manager, sample_data):
        """Test data sorting."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        result = csv_manager.sort_data("test", "age", ascending=False)
        
        assert result["success"] is True
        assert result["sorted_data"][0]["name"] == "Charlie"  # age 35
        assert result["sorted_data"][-1]["name"] == "Alice"   # age 25
    
    def test_group_data(self, csv_manager):
        """Test data grouping."""
        headers = ["department", "salary", "count"]
        data = [
            ["Engineering", 70000, 1],
            ["Engineering", 80000, 1],
            ["Sales", 50000, 1],
            ["Sales", 55000, 1]
        ]
        csv_manager.create_csv("test", headers, data)
        result = csv_manager.group_data("test", "department", {"salary": "mean"})
        
        assert result["success"] is True
        assert result["group_count"] == 2
        
        # Find Engineering group
        eng_group = next(g for g in result["grouped_data"] if g["department"] == "Engineering")
        assert eng_group["salary"] == 75000  # (70000 + 80000) / 2
    
    def test_validate_data(self, csv_manager):
        """Test data validation."""
        headers = ["name", "age", "email"]
        data = [
            ["Alice", 25, "alice@email.com"],
            ["Bob", None, "bob@email.com"],  # Missing age
            ["Alice", 25, "alice@email.com"],  # Duplicate
            [None, None, None]  # Empty row
        ]
        csv_manager.create_csv("test", headers, data)
        result = csv_manager.validate_data("test")
        
        assert result["success"] is True
        assert result["is_valid"] is False  # Has issues
        assert len(result["issues"]) > 0  # Empty rows
        assert len(result["warnings"]) > 0  # Duplicates, missing values
    
    def test_delete_csv(self, csv_manager, sample_data):
        """Test CSV file deletion."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        file_path = Path(csv_manager.storage_path) / "test.csv"
        assert file_path.exists()
        
        result = csv_manager.delete_csv("test")
        assert result["success"] is True
        assert result["backup_created"] is True
        assert not file_path.exists()
    
    def test_list_csv_files(self, csv_manager, sample_data):
        """Test listing CSV files."""
        csv_manager.create_csv("file1", sample_data["headers"])
        csv_manager.create_csv("file2", sample_data["headers"])
        
        result = csv_manager.list_csv_files()
        assert result["success"] is True
        assert result["total_files"] == 2
        
        filenames = [f["filename"] for f in result["csv_files"]]
        assert "file1.csv" in filenames
        assert "file2.csv" in filenames
    
    def test_file_size_limit(self, temp_dir):
        """Test file size limit enforcement."""
        # Create manager with very small size limit
        manager = CSVManager(storage_path=temp_dir, max_file_size_mb=0.001)  # 1KB
        
        # Create large data
        headers = ["col1", "col2", "col3"]
        large_data = [["x" * 100, "y" * 100, "z" * 100] for _ in range(100)]
        
        with pytest.raises(ValueError, match="File size exceeds limit"):
            manager.create_csv("large", headers, large_data)
    
    def test_backup_creation(self, csv_manager, sample_data):
        """Test backup file creation."""
        csv_manager.create_csv("test", sample_data["headers"], sample_data["data"])
        
        # Update file (should create backup)
        csv_manager.update_csv("test", 0, "age", 99)
        
        # Check backup directory
        backup_dir = Path(csv_manager.storage_path) / ".csv_backups"
        assert backup_dir.exists()
        
        backup_files = list(backup_dir.glob("test_*.csv"))
        assert len(backup_files) > 0


@pytest.mark.asyncio
class TestMCPServerIntegration:
    """Integration tests for MCP server functionality."""
    
    async def test_server_tools_registration(self):
        """Test that all tools are properly registered."""
        from csv_mcp_server.server import mcp
        
        # Get registered tools
        tools = []
        for name, tool in mcp._tools.items():
            tools.append(name)
        
        expected_tools = [
            "create_csv", "read_csv", "update_csv", "add_row", "remove_row",
            "get_info", "get_statistics", "filter_data", "sort_data",
            "group_data", "validate_data", "delete_csv", "list_csv_files"
        ]
        
        for expected_tool in expected_tools:
            assert expected_tool in tools
    
    async def test_server_resources_registration(self):
        """Test that resources are properly registered."""
        from csv_mcp_server.server import mcp
        
        # Check that resource templates are registered
        resources = []
        for template in mcp._resource_templates:
            resources.append(template.uri_template)
        
        assert "csv://{filename}" in resources
        assert "csv-info://{filename}" in resources
    
    async def test_server_prompts_registration(self):
        """Test that prompts are properly registered."""
        from csv_mcp_server.server import mcp
        
        # Get registered prompts
        prompts = []
        for name, prompt in mcp._prompts.items():
            prompts.append(name)
        
        expected_prompts = ["analyze_csv", "transform_csv"]
        
        for expected_prompt in expected_prompts:
            assert expected_prompt in prompts


if __name__ == "__main__":
    pytest.main(["-v", __file__])

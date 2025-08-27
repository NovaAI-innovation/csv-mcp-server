"""
Tests for absolute path functionality in the CSV MCP server.
"""

import pytest
import tempfile
import os
from pathlib import Path
from csv_mcp_server.csv_manager import CSVManager


class TestAbsolutePaths:
    """Test absolute path functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="test_absolute_"))
        self.csv_manager = CSVManager(
            storage_path=str(self.temp_dir),
            max_file_size_mb=10,
            backup_enabled=False
        )
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
    
    def test_absolute_path_support_enabled(self):
        """Test that absolute path support is enabled by default."""
        assert self.csv_manager.support_absolute_paths is True
    
    def test_create_csv_with_absolute_path(self):
        """Test creating a CSV file using an absolute path."""
        csv_path = self.temp_dir / "test_absolute.csv"
        absolute_path = str(csv_path.absolute())
        
        result = self.csv_manager.create_csv(
            absolute_path,
            headers=["Name", "Value"],
            data=[["Test", 42]]
        )
        
        assert result["success"] is True
        assert result["filepath"] == absolute_path
        assert result["rows_created"] == 1
        assert csv_path.exists()
    
    def test_read_csv_with_absolute_path(self):
        """Test reading a CSV file using an absolute path."""
        # First create a file
        csv_path = self.temp_dir / "test_read.csv"
        absolute_path = str(csv_path.absolute())
        
        self.csv_manager.create_csv(
            absolute_path,
            headers=["A", "B"],
            data=[["1", "2"], ["3", "4"]]
        )
        
        # Now read it
        result = self.csv_manager.read_csv(absolute_path)
        
        assert result["success"] is True
        assert result["total_rows"] == 2
        assert result["columns"] == ["A", "B"]
    
    def test_path_info_absolute_path(self):
        """Test getting path information for absolute paths."""
        csv_path = self.temp_dir / "test_info.csv"
        absolute_path = str(csv_path.absolute())
        
        # Create the file first
        self.csv_manager.create_csv(
            absolute_path,
            headers=["Test"],
            data=[["Value"]]
        )
        
        # Get path info
        result = self.csv_manager.get_absolute_path_info(absolute_path)
        
        assert result["success"] is True
        assert result["is_absolute"] is True
        assert result["file_exists"] is True
        assert result["is_file"] is True
        assert result["path_valid"] is True
    
    def test_path_info_relative_path(self):
        """Test getting path information for relative paths."""
        result = self.csv_manager.get_absolute_path_info("test_relative.csv")
        
        assert result["success"] is True
        assert result["is_absolute"] is False
        assert result["path_valid"] is True
    
    def test_system_directory_protection(self):
        """Test that system directories are protected."""
        # Test Windows system directory
        windows_sys_path = "C:/Windows/System32/test.csv"
        result = self.csv_manager.get_absolute_path_info(windows_sys_path)
        
        assert result["success"] is True
        assert result["is_absolute"] is True
        assert result["path_valid"] is False  # Should be blocked
    
    def test_directory_creation_for_absolute_paths(self):
        """Test that directories are created when needed for absolute paths."""
        # Create a path with a non-existent subdirectory
        sub_dir = self.temp_dir / "new_subdir" / "another_level"
        csv_path = sub_dir / "test.csv"
        absolute_path = str(csv_path.absolute())
        
        # This should create the directories automatically
        result = self.csv_manager.create_csv(
            absolute_path,
            headers=["Test"],
            data=[["Value"]]
        )
        
        assert result["success"] is True
        assert csv_path.exists()
        assert sub_dir.exists()
    
    def test_backward_compatibility_relative_paths(self):
        """Test that relative paths still work as before."""
        result = self.csv_manager.create_csv(
            "test_relative.csv",
            headers=["Test"],
            data=[["Value"]]
        )
        
        assert result["success"] is True
        # Should be created in the storage directory
        expected_path = self.temp_dir / "test_relative.csv"
        assert expected_path.exists()
    
    def test_path_validation_symlinks(self):
        """Test path validation with symbolic links (if supported)."""
        # Create a test file
        original_path = self.temp_dir / "original.csv"
        symlink_path = self.temp_dir / "symlink.csv"
        
        self.csv_manager.create_csv(
            str(original_path),
            headers=["Test"],
            data=[["Value"]]
        )
        
        # Try to create a symlink (this might not work on Windows)
        try:
            symlink_path.symlink_to(original_path)
            
            # Test the symlink
            result = self.csv_manager.get_absolute_path_info(str(symlink_path))
            assert result["success"] is True
            assert result["path_valid"] is True
            
        except (OSError, NotImplementedError):
            # Symlinks not supported on this system, skip test
            pytest.skip("Symlinks not supported on this system")
    
    def test_large_absolute_paths(self):
        """Test handling of very long absolute paths."""
        # Create a deeply nested directory structure
        deep_path = self.temp_dir
        for i in range(10):
            deep_path = deep_path / f"level_{i}"
        
        csv_path = deep_path / "deep_file.csv"
        absolute_path = str(csv_path.absolute())
        
        # This should work and create all directories
        result = self.csv_manager.create_csv(
            absolute_path,
            headers=["Depth", "Value"],
            data=[[10, "Deep"]]
        )
        
        assert result["success"] is True
        assert csv_path.exists()
        assert deep_path.exists()


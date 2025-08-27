"""
Main MCP server implementation for CSV file management.
"""

import asyncio
import os
import logging
from typing import Any, Dict, List, Optional, Union
from pathlib import Path

from mcp.server.fastmcp import FastMCP, Context
from mcp.types import TextContent, Resource
from pydantic import AnyUrl

# Handle both direct execution and package import
try:
    from .csv_manager import CSVManager
except ImportError:
    # When running directly, import from current directory
    from csv_manager import CSVManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Server configuration from environment variables
CSV_STORAGE_PATH = os.getenv("CSV_STORAGE_PATH", ".")
CSV_MAX_FILE_SIZE = int(os.getenv("CSV_MAX_FILE_SIZE", "50"))
CSV_BACKUP_ENABLED = os.getenv("CSV_BACKUP_ENABLED", "true").lower() == "true"
CSV_SUPPORT_ABSOLUTE_PATHS = os.getenv("CSV_SUPPORT_ABSOLUTE_PATHS", "true").lower() == "true"

# Create FastMCP server instance
mcp = FastMCP("CSV Management Server")

# Initialize CSV manager
csv_manager = CSVManager(
    storage_path=CSV_STORAGE_PATH,
    max_file_size_mb=CSV_MAX_FILE_SIZE,
    backup_enabled=CSV_BACKUP_ENABLED
)


# Tools
@mcp.tool()
def create_csv(
    filename: str,
    headers: List[str],
    data: Optional[List[List[Any]]] = None
) -> Dict[str, Any]:
    """
    Create a new CSV file with headers and optional initial data.
    
    Args:
        filename: Name of the CSV file to create (without .csv extension)
        headers: List of column headers
        data: Optional list of rows, where each row is a list of values
    
    Returns:
        Dictionary with creation results and file information
    """
    try:
        return csv_manager.create_csv(filename, headers, data)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def read_csv(filename: str, limit: Optional[int] = None) -> Dict[str, Any]:
    """
    Read and return CSV file contents.
    
    Args:
        filename: Name of the CSV file to read
        limit: Optional limit on number of rows to return
    
    Returns:
        Dictionary with file contents and metadata
    """
    try:
        return csv_manager.read_csv(filename, limit)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def update_csv(
    filename: str,
    row_index: int,
    column: str,
    value: Any
) -> Dict[str, Any]:
    """
    Update a specific cell in the CSV file.
    
    Args:
        filename: Name of the CSV file to update
        row_index: Zero-based index of the row to update
        column: Name of the column to update
        value: New value for the cell
    
    Returns:
        Dictionary with update results
    """
    try:
        return csv_manager.update_csv(filename, row_index, column, value)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def add_row(filename: str, row_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Add a new row to the CSV file.
    
    Args:
        filename: Name of the CSV file
        row_data: Dictionary mapping column names to values
    
    Returns:
        Dictionary with addition results
    """
    try:
        return csv_manager.add_row(filename, row_data)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def remove_row(filename: str, row_index: int) -> Dict[str, Any]:
    """
    Remove a specific row from the CSV file.
    
    Args:
        filename: Name of the CSV file
        row_index: Zero-based index of the row to remove
    
    Returns:
        Dictionary with removal results
    """
    try:
        return csv_manager.remove_row(filename, row_index)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_info(filename: str) -> Dict[str, Any]:
    """
    Get basic information about a CSV file.
    
    Args:
        filename: Name of the CSV file
    
    Returns:
        Dictionary with file metadata and structure information
    """
    try:
        return csv_manager.get_info(filename)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_statistics(filename: str) -> Dict[str, Any]:
    """
    Get statistical summary of numeric columns in the CSV file.
    
    Args:
        filename: Name of the CSV file
    
    Returns:
        Dictionary with statistical analysis of numeric columns
    """
    try:
        return csv_manager.get_statistics(filename)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def filter_data(
    filename: str,
    conditions: Dict[str, Any],
    limit: Optional[int] = None
) -> Dict[str, Any]:
    """
    Filter CSV data based on conditions.
    
    Args:
        filename: Name of the CSV file
        conditions: Dictionary of column conditions. 
                   Simple: {"column": "value"}
                   Complex: {"column": {"gt": 5, "lt": 10, "contains": "text"}}
        limit: Optional limit on number of rows to return
    
    Returns:
        Dictionary with filtered data
    """
    try:
        return csv_manager.filter_data(filename, conditions, limit)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def sort_data(
    filename: str,
    columns: Union[str, List[str]],
    ascending: bool = True,
    limit: Optional[int] = None
) -> Dict[str, Any]:
    """
    Sort CSV data by specified columns.
    
    Args:
        filename: Name of the CSV file
        columns: Column name or list of column names to sort by
        ascending: Whether to sort in ascending order
        limit: Optional limit on number of rows to return
    
    Returns:
        Dictionary with sorted data
    """
    try:
        return csv_manager.sort_data(filename, columns, ascending, limit)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def group_data(
    filename: str,
    group_by: Union[str, List[str]],
    aggregations: Dict[str, str]
) -> Dict[str, Any]:
    """
    Group and aggregate CSV data.
    
    Args:
        filename: Name of the CSV file
        group_by: Column name or list of column names to group by
        aggregations: Dictionary mapping column names to aggregation functions
                     (sum, mean, count, min, max, std, etc.)
    
    Returns:
        Dictionary with grouped and aggregated data
    """
    try:
        return csv_manager.group_data(filename, group_by, aggregations)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def validate_data(filename: str) -> Dict[str, Any]:
    """
    Validate CSV data integrity and format.
    
    Args:
        filename: Name of the CSV file
    
    Returns:
        Dictionary with validation results, issues, and warnings
    """
    try:
        return csv_manager.validate_data(filename)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def delete_csv(filename: str) -> Dict[str, Any]:
    """
    Delete a CSV file (with backup if enabled).
    
    Args:
        filename: Name of the CSV file to delete
    
    Returns:
        Dictionary with deletion results
    """
    try:
        return csv_manager.delete_csv(filename)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def list_csv_files() -> Dict[str, Any]:
    """
    List all CSV files in the storage directory.
    
    Returns:
        Dictionary with list of CSV files and their metadata
    """
    try:
        return csv_manager.list_csv_files()
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_path_info(filepath: str) -> Dict[str, Any]:
    """
    Get detailed information about a file path, supporting both relative and absolute paths.
    
    Args:
        filepath: The file path to analyze (can be relative or absolute)
    
    Returns:
        Dictionary with comprehensive path information including:
        - Whether the path is absolute or relative
        - Resolved path (following symlinks)
        - Parent directory information
        - File existence and accessibility
        - Safety validation for absolute paths
    """
    try:
        return csv_manager.get_absolute_path_info(filepath)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def create_csv_at_path(
    filepath: str,
    headers: List[str],
    data: Optional[List[List[Any]]] = None
) -> Dict[str, Any]:
    """
    Create a new CSV file at a specific path (absolute or relative).
    
    Args:
        filepath: Full path where the CSV file should be created
        headers: List of column headers
        data: Optional list of rows, where each row is a list of values
    
    Returns:
        Dictionary with creation results and file information
    """
    try:
        return csv_manager.create_csv(filepath, headers, data)
    except Exception as e:
        return {"success": False, "error": str(e)}


# Resources
@mcp.resource("csv://{filename}")
def get_csv_resource(filename: str) -> str:
    """
    Get CSV file contents as a resource.
    
    Args:
        filename: Name of the CSV file
    
    Returns:
        CSV file contents as string
    """
    try:
        result = csv_manager.read_csv(filename)
        if result["success"]:
            # Convert to CSV string format
            import pandas as pd
            df = pd.DataFrame(result["data"])
            return df.to_csv(index=False)
        else:
            return f"Error reading CSV: {result['error']}"
    except Exception as e:
        return f"Error accessing CSV resource: {str(e)}"


@mcp.resource("csv-info://{filename}")
def get_csv_info_resource(filename: str) -> str:
    """
    Get CSV file metadata as a resource.
    
    Args:
        filename: Name of the CSV file
    
    Returns:
        JSON string with file information
    """
    try:
        result = csv_manager.get_info(filename)
        if result["success"]:
            import json
            return json.dumps(result, indent=2)
        else:
            return f"Error getting CSV info: {result['error']}"
    except Exception as e:
        return f"Error accessing CSV info resource: {str(e)}"


# Prompts
@mcp.prompt("analyze_csv")
def analyze_csv_prompt(filename: str, analysis_type: str = "basic") -> str:
    """
    Generate analysis prompts for CSV data.
    
    Args:
        filename: Name of the CSV file to analyze
        analysis_type: Type of analysis (basic, statistical, exploratory)
    
    Returns:
        Analysis prompt text
    """
    try:
        info_result = csv_manager.get_info(filename)
        stats_result = csv_manager.get_statistics(filename)
        
        if not info_result["success"]:
            return f"Error accessing file {filename}: {info_result['error']}"
        
        base_prompt = f"""
Analyze the CSV file '{filename}' with the following characteristics:
- Rows: {info_result['rows']}
- Columns: {info_result['columns']}
- Column names: {', '.join(info_result['column_names'])}
- File size: {info_result['size_mb']} MB

"""
        
        if analysis_type == "basic":
            base_prompt += """
Please provide:
1. A summary of the data structure
2. Identification of key columns and their purposes
3. Any obvious patterns or anomalies
4. Recommendations for data cleaning if needed
"""
        elif analysis_type == "statistical" and stats_result["success"]:
            base_prompt += f"""
Numeric columns available: {', '.join(stats_result.get('numeric_columns', []))}

Please provide:
1. Statistical interpretation of the numeric data
2. Distribution analysis
3. Correlation insights
4. Outlier detection
5. Predictive analysis opportunities
"""
        elif analysis_type == "exploratory":
            base_prompt += """
Please provide:
1. Data quality assessment
2. Missing value analysis
3. Unique value distributions
4. Potential relationships between variables
5. Suggestions for further analysis
6. Data visualization recommendations
"""
        
        return base_prompt
        
    except Exception as e:
        return f"Error generating analysis prompt: {str(e)}"


@mcp.prompt("transform_csv")
def transform_csv_prompt(filename: str, goal: str = "general") -> str:
    """
    Generate transformation suggestions for CSV data.
    
    Args:
        filename: Name of the CSV file
        goal: Transformation goal (clean, normalize, aggregate, pivot)
    
    Returns:
        Transformation suggestion prompt
    """
    try:
        info_result = csv_manager.get_info(filename)
        validation_result = csv_manager.validate_data(filename)
        
        if not info_result["success"]:
            return f"Error accessing file {filename}: {info_result['error']}"
        
        base_prompt = f"""
CSV Transformation Analysis for '{filename}':

Current Structure:
- Rows: {info_result['rows']}
- Columns: {', '.join(info_result['column_names'])}
"""
        
        if validation_result["success"]:
            if validation_result.get("issues"):
                base_prompt += f"\nData Issues Found:\n- " + "\n- ".join(validation_result["issues"])
            
            if validation_result.get("warnings"):
                base_prompt += f"\nData Warnings:\n- " + "\n- ".join(validation_result["warnings"])
        
        if goal == "clean":
            base_prompt += """

Cleaning Recommendations:
Please suggest transformations to:
1. Handle missing values appropriately
2. Remove or fix duplicate entries
3. Standardize data formats
4. Correct data type inconsistencies
5. Remove outliers if appropriate
"""
        elif goal == "normalize":
            base_prompt += """

Normalization Recommendations:
Please suggest transformations to:
1. Standardize column names and formats
2. Normalize text data (case, spacing, special characters)
3. Convert data types for optimal storage and analysis
4. Create consistent categorical values
5. Scale numeric data if needed for analysis
"""
        elif goal == "aggregate":
            base_prompt += """

Aggregation Opportunities:
Please suggest ways to:
1. Group data by meaningful categories
2. Calculate summary statistics
3. Create derived metrics
4. Consolidate related records
5. Generate pivot tables or cross-tabs
"""
        elif goal == "pivot":
            base_prompt += """

Pivot/Reshape Recommendations:
Please suggest transformations to:
1. Convert wide format to long format or vice versa
2. Create pivot tables for analysis
3. Reshape data for specific analysis needs
4. Create time series formats if applicable
5. Optimize structure for visualization tools
"""
        
        return base_prompt
        
    except Exception as e:
        return f"Error generating transformation prompt: {str(e)}"


def main():
    """Main entry point for the CSV MCP server."""
    import argparse
    
    parser = argparse.ArgumentParser(description="CSV Management MCP Server")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], 
                       default="INFO", help="Logging level")
    
    args = parser.parse_args()
    
    # Configure logging
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    logger.info("Starting CSV MCP Server with stdio transport")
    logger.info(f"Storage path: {CSV_STORAGE_PATH}")
    logger.info(f"Max file size: {CSV_MAX_FILE_SIZE}MB")
    logger.info(f"Backup enabled: {CSV_BACKUP_ENABLED}")
    logger.info(f"Absolute path support: {CSV_SUPPORT_ABSOLUTE_PATHS}")
    
    # Run the server with stdio transport only
    mcp.run()


if __name__ == "__main__":
    main()

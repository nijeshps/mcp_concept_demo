"""
MCP Server for Excel File Operations
Demonstrates Model Context Protocol by exposing Excel operations as tools and resources
"""
import asyncio
import pandas as pd
from mcp.server import Server
from mcp.types import Tool, TextContent, Resource, ImageContent
from mcp.server.stdio import stdio_server
import json
from typing import Any, Optional
import os

# Global storage for loaded Excel data
excel_data: dict[str, pd.DataFrame] = {}
current_file: Optional[str] = None

# Initialize MCP server
app = Server("excel-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available Excel operation tools"""
    return [
        Tool(
            name="load_excel_file",
            description="Load an Excel file and make it available for operations. Returns sheet names and basic info.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the Excel file to load"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="get_sheet_names",
            description="Get list of all sheet names in the loaded Excel file",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_sheet_data",
            description="Get data from a specific sheet with optional row limit",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {
                        "type": "string",
                        "description": "Name of the sheet to retrieve"
                    },
                    "limit": {
                        "type": "number",
                        "description": "Maximum number of rows to return (default: all)",
                        "default": None
                    }
                },
                "required": ["sheet_name"]
            }
        ),
        Tool(
            name="get_column_info",
            description="Get information about columns in a sheet (names, types, sample values)",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {
                        "type": "string",
                        "description": "Name of the sheet"
                    }
                },
                "required": ["sheet_name"]
            }
        ),
        Tool(
            name="query_data",
            description="Query data from a sheet using filters. Supports column selection and filtering.",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {
                        "type": "string",
                        "description": "Name of the sheet to query"
                    },
                    "columns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Columns to include (optional, all if not specified)"
                    },
                    "filter_column": {
                        "type": "string",
                        "description": "Column to filter on (optional)"
                    },
                    "filter_value": {
                        "type": "string",
                        "description": "Value to filter for (optional)"
                    },
                    "limit": {
                        "type": "number",
                        "description": "Maximum rows to return"
                    }
                },
                "required": ["sheet_name"]
            }
        ),
        Tool(
            name="get_statistics",
            description="Calculate statistics (mean, sum, min, max, count) for numeric columns in a sheet",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {
                        "type": "string",
                        "description": "Name of the sheet"
                    },
                    "column": {
                        "type": "string",
                        "description": "Specific column to analyze (optional, all numeric if not specified)"
                    }
                },
                "required": ["sheet_name"]
            }
        ),
        Tool(
            name="group_and_aggregate",
            description="Group data by a column and calculate aggregates",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {
                        "type": "string",
                        "description": "Name of the sheet"
                    },
                    "group_by": {
                        "type": "string",
                        "description": "Column to group by"
                    },
                    "agg_column": {
                        "type": "string",
                        "description": "Column to aggregate"
                    },
                    "agg_function": {
                        "type": "string",
                        "enum": ["sum", "mean", "count", "min", "max"],
                        "description": "Aggregation function to apply"
                    }
                },
                "required": ["sheet_name", "group_by", "agg_column", "agg_function"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    global excel_data, current_file
    
    try:
        if name == "load_excel_file":
            file_path = arguments["file_path"]
            
            if not os.path.exists(file_path):
                return [TextContent(type="text", text=f"Error: File not found: {file_path}")]
            
            # Load all sheets
            excel_data = pd.read_excel(file_path, sheet_name=None, engine='openpyxl')
            current_file = file_path
            
            sheet_info = {}
            for sheet_name, df in excel_data.items():
                sheet_info[sheet_name] = {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names": list(df.columns)
                }
            
            result = {
                "status": "success",
                "file": file_path,
                "sheets": list(excel_data.keys()),
                "sheet_info": sheet_info
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_sheet_names":
            if not excel_data:
                return [TextContent(type="text", text="Error: No Excel file loaded. Use load_excel_file first.")]
            
            return [TextContent(type="text", text=json.dumps({"sheets": list(excel_data.keys())}))]
        
        elif name == "get_sheet_data":
            sheet_name = arguments["sheet_name"]
            limit = arguments.get("limit")
            
            if sheet_name not in excel_data:
                return [TextContent(type="text", text=f"Error: Sheet '{sheet_name}' not found")]
            
            df = excel_data[sheet_name]
            if limit:
                df = df.head(int(limit))
            
            result = {
                "sheet": sheet_name,
                "rows": len(df),
                "data": df.to_dict(orient='records')
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_column_info":
            sheet_name = arguments["sheet_name"]
            
            if sheet_name not in excel_data:
                return [TextContent(type="text", text=f"Error: Sheet '{sheet_name}' not found")]
            
            df = excel_data[sheet_name]
            column_info = {}
            
            for col in df.columns:
                column_info[col] = {
                    "type": str(df[col].dtype),
                    "non_null_count": int(df[col].count()),
                    "null_count": int(df[col].isna().sum()),
                    "sample_values": df[col].dropna().head(3).tolist()
                }
            
            return [TextContent(type="text", text=json.dumps(column_info, indent=2))]
        
        elif name == "query_data":
            sheet_name = arguments["sheet_name"]
            
            if sheet_name not in excel_data:
                return [TextContent(type="text", text=f"Error: Sheet '{sheet_name}' not found")]
            
            df = excel_data[sheet_name].copy()
            
            # Apply column selection
            if "columns" in arguments and arguments["columns"]:
                df = df[arguments["columns"]]
            
            # Apply filter
            if "filter_column" in arguments and "filter_value" in arguments:
                filter_col = arguments["filter_column"]
                filter_val = arguments["filter_value"]
                if filter_col in df.columns:
                    df = df[df[filter_col].astype(str).str.contains(str(filter_val), case=False, na=False)]
            
            # Apply limit
            if "limit" in arguments and arguments["limit"]:
                df = df.head(int(arguments["limit"]))
            
            result = {
                "sheet": sheet_name,
                "rows_returned": len(df),
                "data": df.to_dict(orient='records')
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_statistics":
            sheet_name = arguments["sheet_name"]
            
            if sheet_name not in excel_data:
                return [TextContent(type="text", text=f"Error: Sheet '{sheet_name}' not found")]
            
            df = excel_data[sheet_name]
            
            if "column" in arguments and arguments["column"]:
                # Stats for specific column
                col = arguments["column"]
                if col not in df.columns:
                    return [TextContent(type="text", text=f"Error: Column '{col}' not found")]
                
                if pd.api.types.is_numeric_dtype(df[col]):
                    stats = {
                        col: {
                            "count": int(df[col].count()),
                            "mean": float(df[col].mean()),
                            "sum": float(df[col].sum()),
                            "min": float(df[col].min()),
                            "max": float(df[col].max()),
                            "std": float(df[col].std())
                        }
                    }
                else:
                    stats = {col: "Not a numeric column"}
            else:
                # Stats for all numeric columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                stats = {}
                for col in numeric_cols:
                    stats[col] = {
                        "count": int(df[col].count()),
                        "mean": float(df[col].mean()),
                        "sum": float(df[col].sum()),
                        "min": float(df[col].min()),
                        "max": float(df[col].max()),
                        "std": float(df[col].std())
                    }
            
            return [TextContent(type="text", text=json.dumps(stats, indent=2))]
        
        elif name == "group_and_aggregate":
            sheet_name = arguments["sheet_name"]
            group_by = arguments["group_by"]
            agg_column = arguments["agg_column"]
            agg_function = arguments["agg_function"]
            
            if sheet_name not in excel_data:
                return [TextContent(type="text", text=f"Error: Sheet '{sheet_name}' not found")]
            
            df = excel_data[sheet_name]
            
            if group_by not in df.columns:
                return [TextContent(type="text", text=f"Error: Column '{group_by}' not found")]
            if agg_column not in df.columns:
                return [TextContent(type="text", text=f"Error: Column '{agg_column}' not found")]
            
            grouped = df.groupby(group_by)[agg_column].agg(agg_function)
            result = {
                "group_by": group_by,
                "aggregate": agg_column,
                "function": agg_function,
                "results": grouped.to_dict()
            }
            
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        else:
            return [TextContent(type="text", text=f"Error: Unknown tool '{name}'")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]

@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources (loaded Excel sheets)"""
    if not excel_data:
        return []
    
    resources = []
    for sheet_name in excel_data.keys():
        resources.append(
            Resource(
                uri=f"excel://{current_file}#{sheet_name}",
                name=f"Sheet: {sheet_name}",
                mimeType="application/json",
                description=f"Data from sheet '{sheet_name}' in {os.path.basename(current_file)}"
            )
        )
    
    return resources

@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a resource (sheet data)"""
    # Parse URI: excel://filepath#sheetname
    if not uri.startswith("excel://"):
        raise ValueError("Invalid resource URI")
    
    parts = uri.replace("excel://", "").split("#")
    if len(parts) != 2:
        raise ValueError("Invalid resource URI format")
    
    sheet_name = parts[1]
    
    if sheet_name not in excel_data:
        raise ValueError(f"Sheet '{sheet_name}' not found")
    
    df = excel_data[sheet_name]
    return json.dumps({
        "sheet": sheet_name,
        "rows": len(df),
        "columns": list(df.columns),
        "data": df.to_dict(orient='records')
    }, indent=2)

async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())

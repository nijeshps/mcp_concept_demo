# MCP Excel Demo - Complete Documentation

## Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Architecture](#architecture)
4. [API Reference](#api-reference)
5. [User Guide](#user-guide)
6. [MCP Concepts](#mcp-concepts)
7. [Troubleshooting](#troubleshooting)
8. [Development](#development)

---

## Overview

The **MCP Excel Demo** is a web application that demonstrates the **Model Context Protocol (MCP)** by exposing Excel file operations as standardized tools and resources. It provides an interactive interface for exploring, querying, and analyzing Excel data.

### Key Features

- 📁 **Server-Side File Loading** - Load sample data without file upload dialogs
- 📊 **Interactive Data Viewing** - Browse Excel data with pagination
- 🔍 **Dynamic Querying** - Filter data by column values
- 📈 **Statistical Analysis** - Calculate mean, sum, min, max, standard deviation
- 🔢 **Data Aggregation** - Group by columns and apply aggregate functions
- 🎨 **Modern UI** - Dark mode with glassmorphism design

### Technology Stack

- **Backend**: Python 3.8+, Flask, Pandas, OpenPyXL
- **MCP**: Model Context Protocol SDK
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Data Format**: Excel (.xlsx, .xls)

---

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Virtual environment (recommended)
- Modern web browser (Edge, Chrome, Firefox)

### Installation

1. **Navigate to project directory**:
   ```bash
   cd c:\Project_Data\mcp_concept_demo
   ```

2. **Activate virtual environment**:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies** (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate sample data** (if not already created):
   ```bash
   python create_sample_excel.py
   ```

### Running the Application

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open your browser** to:
   ```
   http://localhost:5000/simple.html
   ```

3. **Load sample data**:
   - Click the "Load Sample Data (sample_data.xlsx)" button
   - No file upload needed - data loads from server!

4. **Explore the data**:
   - Select a sheet (Sales, Employees, or Inventory)
   - Use the 4 tabs to interact with data

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                     Web Browser                         │
│  ┌───────────────────────────────────────────────────┐ │
│  │  UI (simple.html + simple.js + style.css)         │ │
│  └───────────────────────────────────────────────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST API
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Flask Web Server (app.py)                  │
│  ┌───────────────────────────────────────────────────┐ │
│  │  REST API Endpoints                               │ │
│  │  - /api/load-sample                               │ │
│  │  - /api/upload                                    │ │
│  │  - /api/mcp/tool                                  │ │
│  │  - /api/sheets                                    │ │
│  └───────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────┐ │
│  │  MCP Tool Handler (call_mcp_tool)                │ │
│  └───────────────────────────────────────────────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │ Pandas Operations
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Excel Files (sample_data.xlsx)             │
│  - Sales Sheet (200 records)                            │
│  - Employees Sheet (8 records)                          │
│  - Inventory Sheet (8 records)                          │
└─────────────────────────────────────────────────────────┘
```

### MCP Implementation

The application demonstrates MCP by:

1. **Tools**: Excel operations exposed as callable tools
   - `load_excel_file`
   - `get_sheet_data`
   - `query_data`
   - `get_statistics`
   - `group_and_aggregate`

2. **Resources**: Excel sheets accessible as resources
   - URI format: `excel://filepath#sheetname`

3. **Standardized Interface**: JSON-based request/response

---

## API Reference

### REST Endpoints

#### POST /api/load-sample

Load the sample Excel file from the server.

**Request**: No body required

**Response**:
```json
{
  "status": "success",
  "file": "c:/Project_Data/mcp_concept_demo/sample_data.xlsx",
  "sheets": ["Sales", "Employees", "Inventory"],
  "sheet_info": {
    "Sales": {
      "rows": 200,
      "columns": 8,
      "column_names": ["Date", "Product", "Region", ...]
    }
  }
}
```

#### POST /api/upload

Upload an Excel file from the client.

**Request**: `multipart/form-data` with file field

**Response**: Same as `/api/load-sample`

#### POST /api/mcp/tool

Call an MCP tool.

**Request**:
```json
{
  "tool": "get_sheet_data",
  "arguments": {
    "sheet_name": "Sales",
    "limit": 50
  }
}
```

**Response**:
```json
{
  "sheet": "Sales",
  "rows": 50,
  "columns": ["Date", "Product", "Region", ...],
  "data": [
    {"Date": "2025-10-20", "Product": "Laptop", ...},
    ...
  ]
}
```

#### GET /api/sheets

Get list of sheets in the currently loaded file.

**Response**:
```json
{
  "sheets": ["Sales", "Employees", "Inventory"]
}
```

### MCP Tools

#### load_excel_file

Load an Excel file and retrieve metadata.

**Arguments**:
```json
{
  "file_path": "path/to/file.xlsx"
}
```

**Returns**: File info, sheet names, and sheet metadata

#### get_sheet_data

Retrieve data from a specific sheet.

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "limit": 100  // optional
}
```

**Returns**: Sheet data as array of objects

#### query_data

Filter and query data with conditions.

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "filter_column": "Region",
  "filter_value": "North",
  "limit": 100
}
```

**Returns**: Filtered data

#### get_statistics

Calculate statistics for numeric columns.

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "column": "Total Price"  // optional, all numeric if omitted
}
```

**Returns**:
```json
{
  "Total Price": {
    "count": 200,
    "mean": 1234.56,
    "sum": 246912.00,
    "min": 5.00,
    "max": 30000.00,
    "std": 2345.67
  }
}
```

#### group_and_aggregate

Group data and apply aggregation functions.

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "group_by": "Region",
  "agg_column": "Total Price",
  "agg_function": "sum"  // sum, mean, count, min, max
}
```

**Returns**:
```json
{
  "group_by": "Region",
  "aggregate": "Total Price",
  "function": "sum",
  "results": {
    "North": 50000.00,
    "South": 45000.00,
    "East": 60000.00,
    "West": 55000.00
  }
}
```

---

## User Guide

### Loading Data

#### Option 1: Load Sample Data (Recommended)
1. Click "Load Sample Data (sample_data.xlsx)" button
2. Data loads instantly from server
3. No file dialogs or uploads needed

#### Option 2: Upload Your Own File
1. Use the file input to select an Excel file
2. Only .xlsx and .xls files are supported
3. Maximum file size: 16MB

### Viewing Data

1. **Select a sheet** from the dropdown
2. **Set row limit** (default: 50, max: 1000)
3. **Click "Load Data"**
4. Data appears in an interactive table

### Querying Data

1. Switch to the **Query** tab
2. **Select filter column** (e.g., "Region")
3. **Enter filter value** (e.g., "North")
4. **Set result limit**
5. **Click "Execute Query"**

The query performs case-insensitive substring matching.

### Calculating Statistics

1. Switch to the **Statistics** tab
2. **Select a column** (optional - leave blank for all numeric columns)
3. **Click "Calculate"**
4. View statistics cards showing:
   - Count, Mean, Sum
   - Min, Max, Standard Deviation

### Aggregating Data

1. Switch to the **Aggregate** tab
2. **Select "Group By" column** (e.g., "Region")
3. **Select "Aggregate Column"** (e.g., "Total Price")
4. **Choose function** (Sum, Mean, Count, Min, Max)
5. **Click "Aggregate"**
6. Results show aggregated values per group

---

## MCP Concepts

### What is MCP?

The **Model Context Protocol (MCP)** is a standardized way to expose functionality as tools and resources that can be discovered and invoked programmatically.

### MCP in This Demo

This application demonstrates MCP by:

1. **Tool Discovery**: All Excel operations are exposed as discoverable tools
2. **Standardized Interface**: Consistent JSON-based input/output
3. **Resource Exposure**: Excel sheets as accessible resources
4. **Protocol Compliance**: Follows MCP specification patterns

### Example MCP Flow

```javascript
// Client requests tool execution
POST /api/mcp/tool
{
  "tool": "get_statistics",
  "arguments": {
    "sheet_name": "Sales",
    "column": "Total Price"
  }
}

// Server processes via MCP tool handler
// Returns standardized response
{
  "Total Price": {
    "count": 200,
    "mean": 1234.56,
    ...
  }
}
```

---

## Troubleshooting

### Server Won't Start

**Problem**: `Address already in use` error

**Solution**: 
- Another instance is running on port 5000
- Stop other Flask servers or change port in `app.py`

### File Upload Issues

**Problem**: Mobile upload QR code appears

**Solution**:
- Use the simplified version at `/simple.html`
- Click "Load Sample Data" button instead
- No file upload needed!

### Data Not Loading

**Problem**: Tabs don't appear after loading file

**Solution**:
1. Open browser Developer Tools (F12)
2. Check Console for JavaScript errors
3. Verify server is running at `http://localhost:5000`
4. Try refreshing the page

### Statistics Show "Not a numeric column"

**Problem**: Selected column isn't numeric

**Solution**:
- Choose a different column
- Or leave column blank to see all numeric columns

---

## Development

### Project Structure

```
mcp_concept_demo/
├── app.py                      # Flask web server
├── excel_mcp_server.py         # MCP server (reference)
├── create_sample_excel.py      # Sample data generator
├── requirements.txt            # Python dependencies
├── sample_data.xlsx            # Generated sample file
├── static/
│   ├── index.html             # Original UI (with file upload)
│   ├── simple.html            # Simplified UI (server-side loading)
│   ├── debug.html             # Debug/test page
│   ├── style.css              # Premium dark mode styling
│   ├── script.js              # Original JavaScript
│   └── simple.js              # Simplified JavaScript
├── uploads/                   # Uploaded files directory
└── README.md                  # Project overview
```

### Adding New MCP Tools

1. **Define tool in `call_mcp_tool` function**:
```python
elif tool_name == "my_new_tool":
    # Tool implementation
    return {"result": "data"}
```

2. **Add frontend function**:
```javascript
async function callMyNewTool() {
    const result = await callMCPTool('my_new_tool', {
        arg1: value1
    });
    // Handle result
}
```

3. **Add UI controls** in HTML

### Customizing Sample Data

Edit `create_sample_excel.py` to:
- Add more sheets
- Change data volume
- Modify column structure
- Add different data types

Run `python create_sample_excel.py` to regenerate.

### Styling Customization

Edit `static/style.css`:
- Color palette in `:root` variables
- Component-specific styles
- Responsive breakpoints

---

## Sample Data Reference

### Sales Sheet (200 records)

| Column | Type | Description |
|--------|------|-------------|
| Date | Date | Transaction date (last 90 days) |
| Product | String | Product name (8 types) |
| Region | String | Sales region (North/South/East/West) |
| Sales Rep | String | Sales representative name |
| Quantity | Integer | Units sold (1-20) |
| Unit Price | Float | Price per unit |
| Total Price | Float | Quantity × Unit Price |
| Status | String | Order status (Completed/Pending/Shipped) |

### Employees Sheet (8 records)

| Column | Type | Description |
|--------|------|-------------|
| Employee ID | String | Unique identifier (E001-E008) |
| Name | String | Employee name |
| Department | String | Department (Sales/Marketing/IT/HR) |
| Salary | Integer | Annual salary |
| Years | Integer | Years of service |

### Inventory Sheet (8 records)

| Column | Type | Description |
|--------|------|-------------|
| Product | String | Product name |
| Stock | Integer | Current stock level |
| Reorder Level | Integer | Minimum stock threshold |
| Supplier | String | Supplier name |
| Last Restocked | Date | Last restock date |

---

## Security Considerations

### Current Implementation

- File uploads limited to 16MB
- Only .xlsx and .xls files accepted
- Files stored in `uploads/` directory
- CORS enabled for development

### Production Recommendations

1. **Add authentication** - Implement user login
2. **Validate file content** - Check for malicious content
3. **Limit file size** - Enforce stricter limits
4. **Sanitize inputs** - Validate all user inputs
5. **Use HTTPS** - Enable SSL/TLS
6. **Rate limiting** - Prevent abuse
7. **Disable debug mode** - Set `debug=False` in production

---

## Performance Optimization

### Current Limits

- Row display limit: 1000 rows max
- File size limit: 16MB
- Default pagination: 50 rows

### Optimization Tips

1. **Use pagination** - Don't load all data at once
2. **Index large files** - Create database indexes
3. **Cache results** - Store frequently accessed data
4. **Lazy loading** - Load data on demand
5. **Compress responses** - Enable gzip compression

---

## License

This project is for educational and demonstration purposes.

## Acknowledgments

Built to demonstrate the Model Context Protocol concept and showcase modern web development practices with Python and Flask.

---

**Version**: 1.0.0  
**Last Updated**: January 2026  
**Author**: MCP Demo Project

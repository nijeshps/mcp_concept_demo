# API Documentation - MCP Excel Demo

## Base URL
```
http://localhost:5000
```

## Authentication
Currently no authentication required (development mode).

---

## REST API Endpoints

### Load Sample Data

Load the pre-generated sample Excel file from the server.

**Endpoint**: `POST /api/load-sample`

**Request**:
```http
POST /api/load-sample HTTP/1.1
Host: localhost:5000
Content-Type: application/json
```

**Response** (200 OK):
```json
{
  "status": "success",
  "file": "c:/Project_Data/mcp_concept_demo/sample_data.xlsx",
  "sheets": ["Sales", "Employees", "Inventory"],
  "sheet_info": {
    "Sales": {
      "rows": 200,
      "columns": 8,
      "column_names": [
        "Date",
        "Product",
        "Region",
        "Sales Rep",
        "Quantity",
        "Unit Price",
        "Total Price",
        "Status"
      ]
    },
    "Employees": {
      "rows": 8,
      "columns": 5,
      "column_names": [
        "Employee ID",
        "Name",
        "Department",
        "Salary",
        "Years"
      ]
    },
    "Inventory": {
      "rows": 8,
      "columns": 5,
      "column_names": [
        "Product",
        "Stock",
        "Reorder Level",
        "Supplier",
        "Last Restocked"
      ]
    }
  }
}
```

**Error Response** (404 Not Found):
```json
{
  "error": "Sample file not found"
}
```

---

### Upload Excel File

Upload an Excel file from the client.

**Endpoint**: `POST /api/upload`

**Request**:
```http
POST /api/upload HTTP/1.1
Host: localhost:5000
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="data.xlsx"
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet

[binary data]
------WebKitFormBoundary--
```

**Response** (200 OK):
Same structure as `/api/load-sample`

**Error Responses**:

400 Bad Request - No file:
```json
{
  "error": "No file part"
}
```

400 Bad Request - Invalid type:
```json
{
  "error": "Invalid file type"
}
```

---

### Call MCP Tool

Execute an MCP tool with specified arguments.

**Endpoint**: `POST /api/mcp/tool`

**Request**:
```http
POST /api/mcp/tool HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "tool": "get_sheet_data",
  "arguments": {
    "sheet_name": "Sales",
    "limit": 50
  }
}
```

**Response** (200 OK):
```json
{
  "sheet": "Sales",
  "rows": 50,
  "columns": [
    "Date",
    "Product",
    "Region",
    "Sales Rep",
    "Quantity",
    "Unit Price",
    "Total Price",
    "Status"
  ],
  "data": [
    {
      "Date": "2025-10-20",
      "Product": "Laptop",
      "Region": "North",
      "Sales Rep": "Alice Johnson",
      "Quantity": 5,
      "Unit Price": 1200.50,
      "Total Price": 6002.50,
      "Status": "Completed"
    }
    // ... more records
  ]
}
```

---

### Get Sheets

Get list of sheets in the currently loaded Excel file.

**Endpoint**: `GET /api/sheets`

**Request**:
```http
GET /api/sheets HTTP/1.1
Host: localhost:5000
```

**Response** (200 OK):
```json
{
  "sheets": ["Sales", "Employees", "Inventory"]
}
```

**Error Response** (400 Bad Request):
```json
{
  "error": "No file loaded"
}
```

---

## MCP Tools Reference

### 1. load_excel_file

Load an Excel file and retrieve metadata.

**Tool Name**: `load_excel_file`

**Arguments**:
```json
{
  "file_path": "path/to/file.xlsx"
}
```

**Returns**:
```json
{
  "status": "success",
  "file": "path/to/file.xlsx",
  "sheets": ["Sheet1", "Sheet2"],
  "sheet_info": {
    "Sheet1": {
      "rows": 100,
      "columns": 5,
      "column_names": ["Col1", "Col2", "Col3", "Col4", "Col5"]
    }
  }
}
```

---

### 2. get_sheet_data

Retrieve data from a specific sheet with optional pagination.

**Tool Name**: `get_sheet_data`

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "limit": 100  // optional, default: all rows
}
```

**Returns**:
```json
{
  "sheet": "Sales",
  "rows": 100,
  "columns": ["Date", "Product", "Region", ...],
  "data": [
    {"Date": "2025-10-20", "Product": "Laptop", ...},
    // ... more records
  ]
}
```

---

### 3. query_data

Filter and query data using column filters.

**Tool Name**: `query_data`

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "filter_column": "Region",      // optional
  "filter_value": "North",        // optional
  "columns": ["Date", "Product"], // optional, select specific columns
  "limit": 100                    // optional
}
```

**Returns**:
```json
{
  "sheet": "Sales",
  "rows_returned": 45,
  "data": [
    {"Date": "2025-10-20", "Product": "Laptop", "Region": "North", ...},
    // ... filtered records
  ]
}
```

**Filter Behavior**:
- Case-insensitive substring matching
- Works on string representation of values
- Returns all rows if no filter specified

---

### 4. get_statistics

Calculate statistical metrics for numeric columns.

**Tool Name**: `get_statistics`

**Arguments**:
```json
{
  "sheet_name": "Sales",
  "column": "Total Price"  // optional, all numeric columns if omitted
}
```

**Returns** (single column):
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

**Returns** (all numeric columns):
```json
{
  "Quantity": {
    "count": 200,
    "mean": 10.5,
    "sum": 2100,
    "min": 1,
    "max": 20,
    "std": 5.67
  },
  "Unit Price": {
    "count": 200,
    "mean": 234.56,
    "sum": 46912.00,
    "min": 5.00,
    "max": 1500.00,
    "std": 345.67
  },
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

**Returns** (non-numeric column):
```json
{
  "Product": "Not a numeric column"
}
```

---

### 5. group_and_aggregate

Group data by a column and apply aggregation functions.

**Tool Name**: `group_and_aggregate`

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

**Supported Aggregation Functions**:
- `sum` - Sum of values
- `mean` - Average of values
- `count` - Count of non-null values
- `min` - Minimum value
- `max` - Maximum value

---

## Error Handling

All endpoints return errors in the following format:

```json
{
  "error": "Error message description"
}
```

### Common Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input or missing required fields |
| 404 | Not Found - Resource not found |
| 500 | Internal Server Error - Server-side processing error |

### Example Error Responses

**Missing Required Field**:
```json
{
  "error": "No file part"
}
```

**Invalid Tool Name**:
```json
{
  "error": "Unknown tool: invalid_tool_name"
}
```

**Sheet Not Found**:
```json
{
  "error": "Sheet 'InvalidSheet' not found"
}
```

**Column Not Found**:
```json
{
  "error": "Column 'InvalidColumn' not found"
}
```

---

## Rate Limiting

Currently no rate limiting implemented (development mode).

**Production Recommendation**: Implement rate limiting to prevent abuse.

---

## CORS Configuration

CORS is enabled for all origins in development mode.

**Current Configuration**:
```python
CORS(app)  # Allows all origins
```

**Production Recommendation**: Restrict to specific origins:
```python
CORS(app, origins=["https://yourdomain.com"])
```

---

## File Size Limits

**Maximum Upload Size**: 16MB

Configured in `app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
```

**Exceeding Limit**: Returns 413 Request Entity Too Large

---

## Supported File Formats

- `.xlsx` - Excel 2007+ (OpenXML format)
- `.xls` - Excel 97-2003 (Binary format)

Other formats will be rejected with error:
```json
{
  "error": "Invalid file type"
}
```

---

## Example Usage

### JavaScript Fetch API

```javascript
// Load sample data
const loadSample = async () => {
  const response = await fetch('http://localhost:5000/api/load-sample', {
    method: 'POST'
  });
  const data = await response.json();
  console.log(data.sheets); // ["Sales", "Employees", "Inventory"]
};

// Call MCP tool
const getStats = async () => {
  const response = await fetch('http://localhost:5000/api/mcp/tool', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      tool: 'get_statistics',
      arguments: {
        sheet_name: 'Sales',
        column: 'Total Price'
      }
    })
  });
  const data = await response.json();
  console.log(data);
};
```

### Python Requests

```python
import requests

# Load sample data
response = requests.post('http://localhost:5000/api/load-sample')
data = response.json()
print(data['sheets'])

# Call MCP tool
response = requests.post(
    'http://localhost:5000/api/mcp/tool',
    json={
        'tool': 'get_statistics',
        'arguments': {
            'sheet_name': 'Sales',
            'column': 'Total Price'
        }
    }
)
stats = response.json()
print(stats)
```

### cURL

```bash
# Load sample data
curl -X POST http://localhost:5000/api/load-sample

# Call MCP tool
curl -X POST http://localhost:5000/api/mcp/tool \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "get_statistics",
    "arguments": {
      "sheet_name": "Sales",
      "column": "Total Price"
    }
  }'
```

---

## Version History

**v1.0.0** - Initial release
- Basic MCP tool implementation
- REST API endpoints
- Sample data generation
- Web UI interface

---

**Last Updated**: January 2026

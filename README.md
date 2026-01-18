# MCP Excel Demo

A demonstration of the **Model Context Protocol (MCP)** concept using Excel file operations. This project showcases how MCP can expose data operations as tools and resources through a modern web interface.

## 🎯 What is MCP?

The Model Context Protocol (MCP) is a standardized way to expose functionality as tools and resources that can be discovered and invoked programmatically. This demo implements:

- **Tools**: Executable operations (load files, query data, calculate statistics)
- **Resources**: Accessible data endpoints (Excel sheets as resources)
- **Standardized Interface**: Consistent API for all operations

## ✨ Features

- 📁 **File Upload**: Drag-and-drop or browse to upload Excel files
- 📊 **Data Viewing**: Interactive table display with pagination
- 🔍 **Query Interface**: Filter and search data dynamically
- 📈 **Statistics**: Calculate mean, sum, min, max, std for numeric columns
- 🔢 **Aggregation**: Group by columns and apply aggregate functions
- 🎨 **Modern UI**: Dark mode with glassmorphism and smooth animations

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Virtual environment (recommended)

### Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Create sample Excel file** (optional):
   ```bash
   python create_sample_excel.py
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser**:
   Navigate to `http://localhost:5000`

## 📁 Project Structure

```
mcp_concept_demo/
├── app.py                    # Flask web server
├── excel_mcp_server.py       # MCP server implementation
├── create_sample_excel.py    # Sample data generator
├── requirements.txt          # Python dependencies
├── static/
│   ├── index.html           # Web UI
│   ├── style.css            # Styling
│   └── script.js            # Client-side logic
└── uploads/                 # Uploaded files directory
```

## 🔧 MCP Tools Available

### 1. `load_excel_file`
Load an Excel file and retrieve sheet information.

**Input**: `{ "file_path": "path/to/file.xlsx" }`

**Output**: Sheet names, row/column counts, column names

### 2. `get_sheet_data`
Retrieve data from a specific sheet.

**Input**: `{ "sheet_name": "Sales", "limit": 50 }`

**Output**: Array of row objects

### 3. `query_data`
Filter and query data with conditions.

**Input**: 
```json
{
  "sheet_name": "Sales",
  "filter_column": "Region",
  "filter_value": "North",
  "limit": 100
}
```

### 4. `get_statistics`
Calculate statistics for numeric columns.

**Input**: `{ "sheet_name": "Sales", "column": "Total Price" }`

**Output**: count, mean, sum, min, max, std

### 5. `group_and_aggregate`
Group data and apply aggregation functions.

**Input**:
```json
{
  "sheet_name": "Sales",
  "group_by": "Region",
  "agg_column": "Total Price",
  "agg_function": "sum"
}
```

## 🎨 UI Features

- **Responsive Design**: Works on desktop and mobile
- **Dark Mode**: Easy on the eyes with vibrant accents
- **Glassmorphism**: Modern frosted glass effects
- **Smooth Animations**: Engaging micro-interactions
- **Real-time Feedback**: Toast notifications and loading states

## 📊 Sample Data

The included sample data generator creates an Excel file with three sheets:

1. **Sales**: 200 sales transactions with products, regions, and prices
2. **Employees**: Employee directory with departments and salaries
3. **Inventory**: Product inventory with stock levels

## 🔄 How It Works

1. **Upload**: User uploads an Excel file through the web UI
2. **MCP Processing**: Flask server calls MCP tools to process the file
3. **Resource Exposure**: Excel sheets become accessible as MCP resources
4. **Interactive Operations**: User can query, filter, and analyze data
5. **Real-time Results**: Results displayed instantly in the UI

## 🛠️ Technology Stack

- **Backend**: Python, Flask, Pandas, OpenPyXL
- **MCP**: Model Context Protocol SDK
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Styling**: Custom CSS with modern design patterns

## 📝 API Endpoints

- `POST /api/upload` - Upload Excel file
- `POST /api/mcp/tool` - Call MCP tool
- `GET /api/sheets` - Get available sheets

## 🎯 Use Cases

- **Data Exploration**: Quick analysis of Excel files
- **MCP Learning**: Understand MCP concepts through practical example
- **Prototype**: Base for building MCP-enabled applications
- **Integration**: Template for exposing data operations via MCP

## 🔐 Security Notes

- File uploads are limited to 16MB
- Only `.xlsx` and `.xls` files are accepted
- Files are stored in the `uploads/` directory
- Consider adding authentication for production use

## 🤝 Contributing

This is a demonstration project. Feel free to:
- Extend MCP tools with new operations
- Enhance the UI with additional features
- Add support for other file formats
- Implement real MCP server communication

## 📄 License

This project is for educational and demonstration purposes.

## 🙏 Acknowledgments

Built to demonstrate the Model Context Protocol concept and showcase modern web development practices.

---

**Happy Exploring! 🚀**


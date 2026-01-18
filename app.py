"""
Flask Web Application for MCP Excel Demo
Provides REST API and serves the web UI
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import subprocess
import asyncio
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='static')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Store current loaded file path
current_excel_file = None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def call_mcp_tool(tool_name, arguments):
    """
    Simulate MCP tool call by directly using pandas
    In a real implementation, this would communicate with the MCP server
    """
    import pandas as pd
    
    try:
        if tool_name == "load_excel_file":
            file_path = arguments["file_path"]
            excel_data = pd.read_excel(file_path, sheet_name=None, engine='openpyxl')
            
            sheet_info = {}
            for sheet_name, df in excel_data.items():
                sheet_info[sheet_name] = {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names": list(df.columns)
                }
            
            return {
                "status": "success",
                "file": file_path,
                "sheets": list(excel_data.keys()),
                "sheet_info": sheet_info
            }
        
        elif tool_name == "get_sheet_data":
            sheet_name = arguments["sheet_name"]
            limit = arguments.get("limit")
            
            excel_data = pd.read_excel(current_excel_file, sheet_name=sheet_name, engine='openpyxl')
            
            if limit:
                excel_data = excel_data.head(int(limit))
            
            return {
                "sheet": sheet_name,
                "rows": len(excel_data),
                "columns": list(excel_data.columns),
                "data": excel_data.to_dict(orient='records')
            }
        
        elif tool_name == "get_statistics":
            sheet_name = arguments["sheet_name"]
            column = arguments.get("column")
            
            df = pd.read_excel(current_excel_file, sheet_name=sheet_name, engine='openpyxl')
            
            if column:
                if pd.api.types.is_numeric_dtype(df[column]):
                    stats = {
                        column: {
                            "count": int(df[column].count()),
                            "mean": float(df[column].mean()),
                            "sum": float(df[column].sum()),
                            "min": float(df[column].min()),
                            "max": float(df[column].max()),
                            "std": float(df[column].std())
                        }
                    }
                else:
                    stats = {column: "Not a numeric column"}
            else:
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
            
            return stats
        
        elif tool_name == "query_data":
            sheet_name = arguments["sheet_name"]
            df = pd.read_excel(current_excel_file, sheet_name=sheet_name, engine='openpyxl')
            
            if "columns" in arguments and arguments["columns"]:
                df = df[arguments["columns"]]
            
            if "filter_column" in arguments and "filter_value" in arguments:
                filter_col = arguments["filter_column"]
                filter_val = arguments["filter_value"]
                if filter_col in df.columns:
                    df = df[df[filter_col].astype(str).str.contains(str(filter_val), case=False, na=False)]
            
            if "limit" in arguments and arguments["limit"]:
                df = df.head(int(arguments["limit"]))
            
            return {
                "sheet": sheet_name,
                "rows_returned": len(df),
                "data": df.to_dict(orient='records')
            }
        
        elif tool_name == "group_and_aggregate":
            sheet_name = arguments["sheet_name"]
            group_by = arguments["group_by"]
            agg_column = arguments["agg_column"]
            agg_function = arguments["agg_function"]
            
            df = pd.read_excel(current_excel_file, sheet_name=sheet_name, engine='openpyxl')
            grouped = df.groupby(group_by)[agg_column].agg(agg_function)
            
            return {
                "group_by": group_by,
                "aggregate": agg_column,
                "function": agg_function,
                "results": grouped.to_dict()
            }
        
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    
    except Exception as e:
        return {"error": str(e)}

@app.route('/')
def index():
    """Serve the main UI"""
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('static', filename)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    global current_excel_file
    
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        current_excel_file = filepath
        
        # Load the file using MCP tool
        result = call_mcp_tool("load_excel_file", {"file_path": filepath})
        
        return jsonify(result)
    
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/api/load-sample', methods=['POST'])
def load_sample():
    """Load the sample Excel file directly from server"""
    global current_excel_file
    
    sample_path = os.path.join(os.getcwd(), 'sample_data.xlsx')
    
    if not os.path.exists(sample_path):
        return jsonify({"error": "Sample file not found"}), 404
    
    current_excel_file = sample_path
    
    # Load the file using MCP tool
    result = call_mcp_tool("load_excel_file", {"file_path": sample_path})
    
    return jsonify(result)

@app.route('/api/mcp/tool', methods=['POST'])
def mcp_tool():
    """Call an MCP tool"""
    data = request.json
    tool_name = data.get('tool')
    arguments = data.get('arguments', {})
    
    result = call_mcp_tool(tool_name, arguments)
    return jsonify(result)

@app.route('/api/sheets', methods=['GET'])
def get_sheets():
    """Get list of sheets in current file"""
    if not current_excel_file:
        return jsonify({"error": "No file loaded"}), 400
    
    import pandas as pd
    excel_file = pd.ExcelFile(current_excel_file, engine='openpyxl')
    return jsonify({"sheets": excel_file.sheet_names})

if __name__ == '__main__':
    print("🚀 MCP Excel Demo Server Starting...")
    print("📊 Access the UI at: http://localhost:5000")
    print("🔧 MCP Tools available via REST API")
    app.run(debug=True, port=5000)

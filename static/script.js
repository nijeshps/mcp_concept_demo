// MCP Excel Demo - Client-side JavaScript

const API_BASE = 'http://localhost:5000/api';

let currentSheets = [];
let currentSheet = null;
let currentColumns = [];

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    setupDragAndDrop();
});

function setupEventListeners() {
    // File input
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);

    // Sheet selector
    document.getElementById('sheetSelect').addEventListener('change', handleSheetChange);

    // Tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
}

function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    const uploadCard = uploadArea.closest('.upload-card');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadCard.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadCard.addEventListener(eventName, () => {
            uploadCard.style.borderColor = 'var(--accent-primary)';
            uploadCard.style.background = 'rgba(99, 102, 241, 0.05)';
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadCard.addEventListener(eventName, () => {
            uploadCard.style.borderColor = '';
            uploadCard.style.background = '';
        });
    });

    uploadCard.addEventListener('drop', handleDrop);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;

    if (files.length > 0) {
        document.getElementById('fileInput').files = files;
        handleFileSelect({ target: { files: files } });
    }
}

async function handleFileSelect(e) {
    const file = e.target.files[0];
    console.log('File selected:', file);

    if (!file) {
        console.log('No file selected');
        return;
    }

    console.log('File details:', {
        name: file.name,
        size: file.size,
        type: file.type
    });

    const formData = new FormData();
    formData.append('file', file);

    showLoading(true);

    try {
        console.log('Uploading to:', `${API_BASE}/upload`);
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        console.log('Response status:', response.status);
        const data = await response.json();
        console.log('Response data:', data);

        if (data.error) {
            console.error('Upload error:', data.error);
            showToast(data.error, 'error');
            return;
        }

        // Update UI
        console.log('Updating UI with file:', file.name);
        document.getElementById('fileName').textContent = file.name;
        document.getElementById('fileInfo').style.display = 'flex';

        currentSheets = data.sheets;
        console.log('Sheets loaded:', currentSheets);
        populateSheetSelector(data.sheet_info);

        // Show explorer section
        console.log('Hiding upload section, showing explorer section');
        document.getElementById('uploadSection').style.display = 'none';
        document.getElementById('explorerSection').style.display = 'block';

        showToast('File loaded successfully!', 'success');
        console.log('Upload complete!');
    } catch (error) {
        console.error('Upload exception:', error);
        showToast('Error uploading file: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

function populateSheetSelector(sheetInfo) {
    const select = document.getElementById('sheetSelect');
    select.innerHTML = '<option value="">Choose a sheet...</option>';

    Object.entries(sheetInfo).forEach(([name, info]) => {
        const option = document.createElement('option');
        option.value = name;
        option.textContent = `${name} (${info.rows} rows × ${info.columns} cols)`;
        select.appendChild(option);
    });
}

function handleSheetChange(e) {
    currentSheet = e.target.value;

    if (!currentSheet) return;

    // Update sheet info
    const selectedOption = e.target.options[e.target.selectedIndex];
    document.getElementById('sheetInfo').textContent = selectedOption.textContent.split('(')[1].replace(')', '');

    // Load columns for filters
    loadSheetColumns();
}

async function loadSheetColumns() {
    if (!currentSheet) return;

    try {
        const result = await callMCPTool('get_sheet_data', {
            sheet_name: currentSheet,
            limit: 1
        });

        if (result.columns) {
            currentColumns = result.columns;
            populateColumnSelectors();
        }
    } catch (error) {
        console.error('Error loading columns:', error);
    }
}

function populateColumnSelectors() {
    // Filter column
    const filterSelect = document.getElementById('filterColumn');
    filterSelect.innerHTML = '<option value="">Select column...</option>';
    currentColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        filterSelect.appendChild(option);
    });

    // Stats column
    const statsSelect = document.getElementById('statsColumn');
    statsSelect.innerHTML = '<option value="">All numeric columns</option>';
    currentColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        statsSelect.appendChild(option);
    });

    // Group by and aggregate columns
    ['groupByColumn', 'aggColumn'].forEach(id => {
        const select = document.getElementById(id);
        select.innerHTML = '<option value="">Select column...</option>';
        currentColumns.forEach(col => {
            const option = document.createElement('option');
            option.value = col;
            option.textContent = col;
            select.appendChild(option);
        });
    });
}

async function loadSheetData() {
    if (!currentSheet) {
        showToast('Please select a sheet first', 'error');
        return;
    }

    const limit = document.getElementById('limitInput').value;

    showLoading(true);

    try {
        const result = await callMCPTool('get_sheet_data', {
            sheet_name: currentSheet,
            limit: parseInt(limit)
        });

        displayDataTable(result.data, result.columns, 'dataTableContainer');
        showToast(`Loaded ${result.rows} rows`, 'success');
    } catch (error) {
        showToast('Error loading data: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

async function executeQuery() {
    if (!currentSheet) {
        showToast('Please select a sheet first', 'error');
        return;
    }

    const filterColumn = document.getElementById('filterColumn').value;
    const filterValue = document.getElementById('filterValue').value;
    const limit = document.getElementById('queryLimit').value;

    showLoading(true);

    try {
        const args = {
            sheet_name: currentSheet,
            limit: parseInt(limit)
        };

        if (filterColumn && filterValue) {
            args.filter_column = filterColumn;
            args.filter_value = filterValue;
        }

        const result = await callMCPTool('query_data', args);

        displayDataTable(result.data, Object.keys(result.data[0] || {}), 'queryResultContainer');
        showToast(`Query returned ${result.rows_returned} rows`, 'success');
    } catch (error) {
        showToast('Error executing query: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

async function calculateStatistics() {
    if (!currentSheet) {
        showToast('Please select a sheet first', 'error');
        return;
    }

    const column = document.getElementById('statsColumn').value;

    showLoading(true);

    try {
        const args = { sheet_name: currentSheet };
        if (column) args.column = column;

        const result = await callMCPTool('get_statistics', args);

        displayStatistics(result);
        showToast('Statistics calculated', 'success');
    } catch (error) {
        showToast('Error calculating statistics: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

async function executeAggregate() {
    if (!currentSheet) {
        showToast('Please select a sheet first', 'error');
        return;
    }

    const groupBy = document.getElementById('groupByColumn').value;
    const aggColumn = document.getElementById('aggColumn').value;
    const aggFunction = document.getElementById('aggFunction').value;

    if (!groupBy || !aggColumn) {
        showToast('Please select both group by and aggregate columns', 'error');
        return;
    }

    showLoading(true);

    try {
        const result = await callMCPTool('group_and_aggregate', {
            sheet_name: currentSheet,
            group_by: groupBy,
            agg_column: aggColumn,
            agg_function: aggFunction
        });

        displayAggregateResults(result);
        showToast('Aggregation complete', 'success');
    } catch (error) {
        showToast('Error executing aggregation: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

async function callMCPTool(tool, args) {
    const response = await fetch(`${API_BASE}/mcp/tool`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ tool, arguments: args })
    });

    const data = await response.json();

    if (data.error) {
        throw new Error(data.error);
    }

    return data;
}

function displayDataTable(data, columns, containerId) {
    const container = document.getElementById(containerId);

    if (!data || data.length === 0) {
        container.innerHTML = '<p class="placeholder">No data to display</p>';
        return;
    }

    const table = document.createElement('table');
    table.className = 'data-table';

    // Header
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    columns.forEach(col => {
        const th = document.createElement('th');
        th.textContent = col;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);
    table.appendChild(thead);

    // Body
    const tbody = document.createElement('tbody');
    data.forEach(row => {
        const tr = document.createElement('tr');
        columns.forEach(col => {
            const td = document.createElement('td');
            const value = row[col];
            td.textContent = value !== null && value !== undefined ? value : '';
            tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });
    table.appendChild(tbody);

    container.innerHTML = '';
    container.appendChild(table);
}

function displayStatistics(stats) {
    const container = document.getElementById('statsContainer');
    container.innerHTML = '';

    Object.entries(stats).forEach(([column, values]) => {
        if (typeof values === 'string') {
            const card = document.createElement('div');
            card.className = 'stat-card';
            card.innerHTML = `<h3>${column}</h3><p>${values}</p>`;
            container.appendChild(card);
            return;
        }

        const card = document.createElement('div');
        card.className = 'stat-card';

        let html = `<h3>${column}</h3>`;
        Object.entries(values).forEach(([stat, value]) => {
            const formattedValue = typeof value === 'number' ? value.toFixed(2) : value;
            html += `
                <div class="stat-item">
                    <span class="stat-label">${stat.charAt(0).toUpperCase() + stat.slice(1)}:</span>
                    <span class="stat-value">${formattedValue}</span>
                </div>
            `;
        });

        card.innerHTML = html;
        container.appendChild(card);
    });
}

function displayAggregateResults(result) {
    const container = document.getElementById('aggregateResultContainer');

    const data = Object.entries(result.results).map(([key, value]) => ({
        [result.group_by]: key,
        [`${result.function}(${result.aggregate})`]: value
    }));

    const columns = [result.group_by, `${result.function}(${result.aggregate})`];

    displayDataTable(data, columns, 'aggregateResultContainer');
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update panels
    document.querySelectorAll('.tab-panel').forEach(panel => {
        panel.classList.toggle('active', panel.id === `${tabName}Tab`);
    });
}

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.toggle('active', show);
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

async function loadSampleFile() {
    showToast('Sample file feature - upload sample_data.xlsx manually', 'error');
}

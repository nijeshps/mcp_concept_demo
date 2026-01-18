"""
Script to create a sample Excel file for MCP demo
"""
import pandas as pd
from datetime import datetime, timedelta
import random

# Create sample data for a sales dataset
def create_sample_data():
    # Generate dates for the last 90 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    products = ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones', 'Webcam', 'USB Cable', 'Desk Lamp']
    regions = ['North', 'South', 'East', 'West']
    sales_reps = ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Wilson', 'Eve Martinez']
    
    data = []
    for _ in range(200):
        date = random.choice(dates)
        product = random.choice(products)
        region = random.choice(regions)
        sales_rep = random.choice(sales_reps)
        quantity = random.randint(1, 20)
        
        # Price varies by product
        price_map = {
            'Laptop': random.uniform(800, 1500),
            'Mouse': random.uniform(15, 50),
            'Keyboard': random.uniform(30, 120),
            'Monitor': random.uniform(200, 600),
            'Headphones': random.uniform(50, 200),
            'Webcam': random.uniform(40, 150),
            'USB Cable': random.uniform(5, 20),
            'Desk Lamp': random.uniform(25, 80)
        }
        
        unit_price = price_map[product]
        total_price = unit_price * quantity
        
        data.append({
            'Date': date.strftime('%Y-%m-%d'),
            'Product': product,
            'Region': region,
            'Sales Rep': sales_rep,
            'Quantity': quantity,
            'Unit Price': round(unit_price, 2),
            'Total Price': round(total_price, 2),
            'Status': random.choice(['Completed', 'Pending', 'Shipped'])
        })
    
    return pd.DataFrame(data)

# Create employee data
def create_employee_data():
    employees = [
        {'Employee ID': 'E001', 'Name': 'Alice Johnson', 'Department': 'Sales', 'Salary': 65000, 'Years': 3},
        {'Employee ID': 'E002', 'Name': 'Bob Smith', 'Department': 'Sales', 'Salary': 58000, 'Years': 2},
        {'Employee ID': 'E003', 'Name': 'Carol Davis', 'Department': 'Sales', 'Salary': 72000, 'Years': 5},
        {'Employee ID': 'E004', 'Name': 'David Wilson', 'Department': 'Marketing', 'Salary': 68000, 'Years': 4},
        {'Employee ID': 'E005', 'Name': 'Eve Martinez', 'Department': 'Sales', 'Salary': 61000, 'Years': 2},
        {'Employee ID': 'E006', 'Name': 'Frank Brown', 'Department': 'IT', 'Salary': 85000, 'Years': 6},
        {'Employee ID': 'E007', 'Name': 'Grace Lee', 'Department': 'HR', 'Salary': 62000, 'Years': 3},
        {'Employee ID': 'E008', 'Name': 'Henry Chen', 'Department': 'IT', 'Salary': 90000, 'Years': 7},
    ]
    return pd.DataFrame(employees)

# Create product inventory data
def create_inventory_data():
    products = ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones', 'Webcam', 'USB Cable', 'Desk Lamp']
    inventory = []
    
    for product in products:
        inventory.append({
            'Product': product,
            'Stock': random.randint(50, 500),
            'Reorder Level': random.randint(20, 100),
            'Supplier': random.choice(['TechSupply Co', 'Global Electronics', 'Prime Distributors']),
            'Last Restocked': (datetime.now() - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d')
        })
    
    return pd.DataFrame(inventory)

# Main execution
if __name__ == '__main__':
    # Create Excel writer
    with pd.ExcelWriter('sample_data.xlsx', engine='openpyxl') as writer:
        # Write sales data
        sales_df = create_sample_data()
        sales_df.to_excel(writer, sheet_name='Sales', index=False)
        
        # Write employee data
        employee_df = create_employee_data()
        employee_df.to_excel(writer, sheet_name='Employees', index=False)
        
        # Write inventory data
        inventory_df = create_inventory_data()
        inventory_df.to_excel(writer, sheet_name='Inventory', index=False)
    
    print("✓ Sample Excel file 'sample_data.xlsx' created successfully!")
    print(f"  - Sales sheet: {len(sales_df)} records")
    print(f"  - Employees sheet: {len(employee_df)} records")
    print(f"  - Inventory sheet: {len(inventory_df)} records")

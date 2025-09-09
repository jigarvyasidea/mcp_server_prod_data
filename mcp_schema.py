import json
import os
import sqlite3
from typing import Dict, Any, List

def load_schema_definition(project_name: str) -> Dict[str, Any]:
    """
    Load schema definition from JSON/YAML file.
    """
    schema_file = f"./schemas/{project_name}_schema.json"
    
    try:
        with open(schema_file, 'r') as file:
            schema = json.load(file)
        return schema
    except FileNotFoundError:
        # Return a default schema if none exists
        return {
            "tables": [
                {
                    "name": "users",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True},
                        {"name": "name", "type": "TEXT"},
                        {"name": "email", "type": "TEXT"},
                        {"name": "age", "type": "INTEGER"},
                        {"name": "created_at", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"}
                    ]
                },
                {
                    "name": "sales",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "primary_key": True},
                        {"name": "user_id", "type": "INTEGER"},
                        {"name": "product", "type": "TEXT"},
                        {"name": "amount", "type": "REAL"},
                        {"name": "sale_date", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"}
                    ]
                }
            ]
        }
    except json.JSONDecodeError as e:
        raise Exception(f"Error parsing schema file: {e}")

def create_table_from_schema(conn: sqlite3.Connection, table_def: Dict[str, Any]):
    """
    Create a database table from schema definition.
    """
    table_name = table_def["name"]
    columns = []
    
    for col_def in table_def["columns"]:
        col_name = col_def["name"]
        col_type = col_def["type"]
        constraints = []
        
        if col_def.get("primary_key"):
            constraints.append("PRIMARY KEY")
        if col_def.get("not_null"):
            constraints.append("NOT NULL")
        if col_def.get("unique"):
            constraints.append("UNIQUE")
        if col_def.get("default"):
            constraints.append(f"DEFAULT {col_def['default']}")
        
        column_def = f"{col_name} {col_type}"
        if constraints:
            column_def += " " + " ".join(constraints)
        
        columns.append(column_def)
    
    create_table_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(columns)});"
    
    cursor = conn.cursor()
    cursor.execute(create_table_sql)
    conn.commit()



def initialize_database_with_schema(project_name: str, conn: sqlite3.Connection):
    """
    Initialize the database with the defined schema for fund analysis.
    """
    schema = load_schema_definition(project_name)
    
    for table_def in schema["tables"]:
        create_table_from_schema(conn, table_def)
    
    # Insert sample fund data if the tables are empty
    cursor = conn.cursor()
    
    # Check if funds table is empty
    cursor.execute("SELECT COUNT(*) as count FROM funds;")
    fund_count = cursor.fetchone()["count"]
    
    if fund_count == 0:
        # Insert sample funds
        sample_funds = [
            (1, 'Vanguard Total Stock Market Index', 'Vanguard', 'Equity', 1250000, 0.04, 4, 8.2, 12.5, 9.8, 11.2, '1992-04-27', 15.2),
            (2, 'Fidelity 500 Index Fund', 'Fidelity', 'Equity', 450000, 0.015, 5, 7.8, 11.9, 9.5, 10.8, '1988-02-17', 12.5),
            # Add all 15 funds from the CSV data
            # ... (include all fund data rows)
        ]
        
        cursor.executemany(
            """INSERT INTO funds (fund_id, fund_name, fund_family, asset_class, aum_millions, 
            expense_ratio, morningstar_rating, ytd_return, one_year_return, three_year_return, 
            five_year_return, inception_date, manager_tenure) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
            sample_funds
        )
    
    # Add sample holdings data
    cursor.execute("SELECT COUNT(*) as count FROM holdings;")
    holdings_count = cursor.fetchone()["count"]
    
    if holdings_count == 0:
        sample_holdings = [
            (1, 1, 'Apple Inc.', 'AAPL', 5.2, 'Technology', 65000),
            (2, 1, 'Microsoft Corporation', 'MSFT', 4.8, 'Technology', 60000),
            (3, 2, 'Apple Inc.', 'AAPL', 6.1, 'Technology', 27450),
            # Add more sample holdings
        ]
        
        cursor.executemany(
            """INSERT INTO holdings (holding_id, fund_id, security_name, ticker, weight, 
            sector, market_value) VALUES (?, ?, ?, ?, ?, ?, ?);""",
            sample_holdings
        )
    
    conn.commit() 
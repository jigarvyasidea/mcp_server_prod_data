#!/usr/bin/env python3
"""
MCP Server implementation using FastMCP.
This server provides tools for natural language to SQL conversion and execution.
"""

import os
import json
import logging
from mcp_tools import server  
from mcp_schema import initialize_database_with_schema
from mcp_utilities import load_data_connection_file, create_connection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("mcp_server.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("MCPServer")

def ensure_directories_exist():
    """Ensure all required directories exist."""
    directories = [
        './config',
        './data/example/files',
        './data/example/prompts',
        './schemas'
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def create_sample_files():
    """Create sample configuration and data files."""
    # Create sample database configuration
    config_data = {
        "db_type": "sqlite",
        "db_path": "./data/example.db"
    }
    with open('./config/example_db_connection.json', 'w') as f:
        json.dump(config_data, f, indent=2)

    # Create sample CSV data
    sample_csv = """id,name,email,age
1,John Doe,john@example.com,30
2,Jane Smith,jane@example.com,25
3,Bob Johnson,bob@example.com,35
4,Alice Brown,alice@example.com,28"""
    with open('./data/example/files/sample_data.csv', 'w') as f:
        f.write(sample_csv)

    # Create sample prompt
    sample_prompt = """You are a helpful assistant that converts natural language queries to SQL.

Schema Information:
{schema_content}

User Query: {query}

Please generate a SQL query that answers the user's question. Only return the SQL query, no additional text."""
    with open('./data/example/prompts/sql_generation.txt', 'w') as f:
        f.write(sample_prompt)

    # Create predefined responses
    predefined_responses = {
        "hello": {"response": "Hello! How can I help you with data queries today?"},
        "what is this system": {"response": "This is the Model Control Platform (MCP) for data querying and analysis."}
    }
    with open('./data/example/predefined_responses.json', 'w') as f:
        json.dump(predefined_responses, f, indent=2)

    # Create sample schema
    sample_schema = {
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
    with open('./schemas/example_schema.json', 'w') as f:
        json.dump(sample_schema, f, indent=2)

def initialize_database():
    """Initialize the database with schema and sample data."""
    project_name = "example"
    db_config = load_data_connection_file(project_name)
    conn = create_connection(db_config)
    try:
        initialize_database_with_schema(project_name, conn)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    # Set up the environment
    ensure_directories_exist()
    create_sample_files()
    initialize_database()

    logger.info("Starting MCP Server...")
    print("MCP Server is running. Tools available:")
    print("- example_data_response(query: str)")
    print("- example_execution_response(sql_query: str)")
    print("- get_database_schema(project_name: str)")
    print("- list_available_projects()")

    # Start the FastMCP server
    server.run()

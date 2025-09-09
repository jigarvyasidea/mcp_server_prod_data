import json
import csv
import sqlite3
import time
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime



def create_connection(db_config: Dict[str, Any]) -> sqlite3.Connection:
    """
    Create a connection to a local SQLite database.
    """
    try:
        db_path = db_config.get('db_path', ':memory:')
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        raise Exception(f"Error connecting to database: {e}")
    

    # now we wiil create funciton to execute query 
def execute_query(conn: sqlite3.Connection, query: str) -> Tuple[List[Dict], float]:
    """
    Execute a SQL query against the local database.
    """
    try:
        cursor = conn.cursor()
        start_time = time.time()
        cursor.execute(query)
        
        if query.strip().upper().startswith('SELECT'):
            results = [dict(row) for row in cursor.fetchall()]
        else:
            results = [{"rows_affected": cursor.rowcount}]
            conn.commit()
        
        execution_time = time.time() - start_time
        return results, execution_time
    except sqlite3.Error as e:
        raise Exception(f"Error executing query: {e}")
    


def read_local_file(path: str) -> bytes:
    """
    Read a local file and return its content as bytes.
    """
    try:
        with open(path, 'rb') as file:
            return file.read()
    except FileNotFoundError:
        raise Exception(f"File not found: {path}")
    except IOError as e:
        raise Exception(f"Error reading file: {e}")
    


def parse_data_file(content: bytes, file_type: str = 'csv') -> str:
    """
    Convert bytes content to string based on file type.
    """
    try:
        decoded_content = content.decode('utf-8')
        
        if file_type == 'csv':
            csv_reader = csv.reader(decoded_content.splitlines())
            formatted_content = "\n".join([",".join(row) for row in csv_reader])
            return formatted_content
        else:
            return decoded_content
    except Exception as e:
        raise Exception(f"Error parsing file: {e}")
    

def load_data_context_file_by_type(project_name: str, file_type: str = 'csv') -> str:
    """
    Load schema files from the data directory.
    """
    data_dir = f"./data/{project_name}/files"
    combined_content = ""
    
    try:
        for filename in os.listdir(data_dir):
            if filename.endswith(f".{file_type}"):
                file_path = os.path.join(data_dir, filename)
                content_bytes = read_local_file(file_path)
                content_str = parse_data_file(content_bytes, file_type)
                combined_content += f"--- {filename} ---\n{content_str}\n\n"
        
        return combined_content
    except FileNotFoundError:
        raise Exception(f"Data directory not found: {data_dir}")
    
def load_prompt_context_from_local(project_name: str) -> str:
    """
    Load prompt templates from the prompts directory.
    """
    prompts_dir = f"./data/{project_name}/prompts"
    combined_prompts = ""
    
    try:
        for filename in os.listdir(prompts_dir):
            if filename.endswith('.txt'):
                file_path = os.path.join(prompts_dir, filename)
                content_bytes = read_local_file(file_path)
                content_str = content_bytes.decode('utf-8')
                combined_prompts += f"--- {filename} ---\n{content_str}\n\n"
        
        return combined_prompts
    except FileNotFoundError:
        raise Exception(f"Prompts directory not found: {prompts_dir}")
    
def load_data_connection_file(project_name: str) -> Dict[str, Any]:
    """
    Load database connection configuration from JSON file.
    """
    config_path = f"./config/{project_name}_db_connection.json"
    
    try:
        with open(config_path, 'r') as file:
            config = json.load(file)
        return config
    except FileNotFoundError:
        return {
            "db_type": "sqlite",
            "db_path": f"./data/{project_name}.db"
        }
    except json.JSONDecodeError as e:
        raise Exception(f"Error parsing config file: {e}")
    

def call_local_llm_model(query: str, schema_content: str, prompt_content: str) -> str:
    """
    Mock AWS Bedrock by converting natural language to SQL.
    """
    # Simple pattern matching for demonstration
    query_lower = query.lower()
    
    if "count" in query_lower and "users" in query_lower:
        return "SELECT COUNT(*) as user_count FROM users;"
    elif "list" in query_lower and "users" in query_lower:
        return "SELECT * FROM users;"
    elif "average" in query_lower and "age" in query_lower:
        return "SELECT AVG(age) as average_age FROM users;"
    elif "total" in query_lower and "sales" in query_lower:
        return "SELECT SUM(amount) as total_sales FROM sales;"
    elif "hello" in query_lower:
        return "Hello! How can I help you with data queries today?"
    elif "what is this system" in query_lower:
        return "This is the Model Control Platform (MCP) for data querying and analysis."
    else:
        return "SELECT * FROM users LIMIT 10;"



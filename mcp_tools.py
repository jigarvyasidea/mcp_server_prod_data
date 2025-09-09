# mcp_tools.py
import json
import os
from typing import Dict, Any, Optional, List
from fastmcp import FastMCP
from mcp_utilities import (
    load_data_context_file_by_type,
    execute_query,
    create_connection,
    load_data_connection_file,
    load_prompt_context_from_local,
    call_local_llm_model,
)

# Initialize FastMCP server
server = FastMCP("MCP Tools Server")


def check_predefined_response(project_name: str, query: str) -> Optional[Dict[str, Any]]:
    """
    Check if the request matches a pre-defined local JSON response file.
    """
    response_file = f"./data/{project_name}/predefined_responses.json"

    try:
        with open(response_file, "r") as file:
            predefined_responses = json.load(file)

        query_lower = query.lower()
        for predefined_query, response in predefined_responses.items():
            if predefined_query.lower() in query_lower:
                return response

        return None
    except (FileNotFoundError, json.JSONDecodeError):
        return None


@server.tool
def Productdata_contnext_response(query: str) -> Dict[str, Any]:
    """
    Tool to handle data responses for the 'example' project, checking for predefined responses first.
    """
    project_name = "example"

    # Check for predefined response
    predefined_response = check_predefined_response(project_name, query)
    if predefined_response:
        return {
            "type": "predefined_response",
            "data": predefined_response,
            "query": query,
        }

    # If no predefined response, proceed with SQL generation
    schema_content = load_data_context_file_by_type(project_name, "csv")
    prompt_content = load_prompt_context_from_local(project_name)
    sql_query = call_local_llm_model(query, schema_content, prompt_content)

    return {
        "type": "generated_sql",
        "sql_query": sql_query,
        "query": query,
    }


@server.tool
def Productdata_execution_response(sql_query: str) -> Dict[str, Any]:
    """
    Tool to execute generated SQL against local database for the 'example' project.
    """
    project_name = "example"
    db_config = load_data_connection_file(project_name)
    conn = create_connection(db_config)

    try:
        results, execution_time = execute_query(conn, sql_query)

        return {
            "type": "execution_result",
            "sql_query": sql_query,
            "results": results,
            "execution_time": execution_time,
            "row_count": len(results),
        }
    except Exception as e:
        return {
            "type": "execution_error",
            "sql_query": sql_query,
            "error": str(e),
        }
    finally:
        conn.close()


@server.tool
def productdata_schema(project_name: str = "example") -> Dict[str, Any]:
    """
    Get the database schema for a specific project.
    """
    from mcp_schema import load_schema_definition

    return load_schema_definition(project_name)


@server.tool
def productdata_avaible_projects() -> List[str]:
    """
    List all available projects in the data directory.
    """
    data_dir = "./data"
    projects = []

    try:
        for item in os.listdir(data_dir):
            if os.path.isdir(os.path.join(data_dir, item)):
                projects.append(item)
        return projects
    except FileNotFoundError:
        return ["example"]  # Fallback default

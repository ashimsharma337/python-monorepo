
import argparse
import json
import re
import uuid
import sys

from mcp.server import MCPServer

mcp = MCPServer(
    "DevTools MCP",
    instructions=(
        "A developer utility server. "
        "Use its tools to validate JSON, explain cron expressions, "
        "and generate UUIDs."
    ),
)


# ------------------------------------------
# TOOL 1: Explain cron expressions
# ------------------------------------------

@mcp.tool()
def explain_cron(expression: str) -> dict:
    """
    Explain a standard five-field cron expression.

    Example: 0 9 * * 1-5
    """

    fields = expression.strip().split()

    if len(fields) != 5:
        return {
            "valid": False,
            "error": "Cron expression must contain exactly 5 fields."
        }

    descriptions = [
        "minute",
        "hour",
        "day of month",
        "month",
        "day of week"
    ]

    for field in fields:
        if not re.fullmatch(r"[\d*/,\-]+", field):
            return {
                "valid": False,
                "error": f"Invalid cron field: {field}"
            }

    return {
        "valid": True,
        "expression": expression,
        "fields": dict(zip(descriptions, fields)),
        "summary": (
            f"Minute: {fields[0]}, "
            f"Hour: {fields[1]}, "
            f"Day of month: {fields[2]}, "
            f"Month: {fields[3]}, "
            f"Day of week: {fields[4]}"
        )
    }


# ------------------------------------------
# TOOL 2: Validate JSON
# ------------------------------------------

@mcp.tool()
def validate_json(content: str) -> dict:
    """Validate JSON and return formatted JSON when valid."""

    try:
        parsed = json.loads(content)

        return {
            "valid": True,
            "message": "Valid JSON.",
            "formatted": json.dumps(parsed, indent=2)
        }

    except json.JSONDecodeError as error:
        return {
            "valid": False,
            "error": error.msg,
            "line": error.lineno,
            "column": error.colno
        }


# ------------------------------------------
# TOOL 3: Generate UUIDs
# ------------------------------------------

@mcp.tool()
def generate_uuid(quantity: int = 1) -> dict:
    """Generate one or more UUID version 4 identifiers."""

    if not 1 <= quantity <= 20:
        return {
            "success": False,
            "error": "Quantity must be between 1 and 20."
        }

    identifiers = [
        str(uuid.uuid4())
        for _ in range(quantity)
    ]

    return {
        "success": True,
        "count": len(identifiers),
        "uuids": identifiers
    }


# ------------------------------------------
# RESOURCE: Developer reference
# ------------------------------------------

@mcp.resource("devtools://reference")
def developer_reference() -> str:
    """A small reference guide for developer utilities."""

    return """
    DevTools MCP Reference

    1. Cron:
       Standard format: minute hour day month weekday
       Example: 0 9 * * 1-5

    2. JSON:
       JSON supports objects, arrays, strings,
       numbers, booleans and null.

    3. UUID:
       UUID v4 is randomly generated.
       Use it for identifiers and test data.
    """


# ------------------------------------------
# PROMPT: Developer assistant
# ------------------------------------------

@mcp.prompt()
def developer_assistant(question: str) -> str:
    """Create a prompt for a developer assistant."""

    return f"""
    You are a helpful senior software engineer.

    Help the user with this developer question:

    {question}

    Explain the solution clearly.
    Provide practical examples where appropriate.
    Use DevTools MCP tools when they are useful.
    """


# ------------------------------------------
# TRANSPORT CONFIGURATION
# ------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="DevTools MCP Server"
    )

    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio"
    )

    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()

    print(
        f"Starting DevTools MCP using {args.transport}",
        file=sys.stderr,
        flush=True,
    )

    if args.transport == "stdio":
        mcp.run(transport="stdio")

    elif args.transport == "sse":
        mcp.run(
            transport="sse",
            host=args.host,
            port=args.port
        )

    else:
        mcp.run(
            transport="streamable-http",
            host=args.host,
            port=args.port
        )


if __name__ == "__main__":
    main()

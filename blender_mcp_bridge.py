#!/usr/bin/env python3
"""
Simple MCP server that bridges Claude Code (stdio) to Blender (socket).

Claude Code communicates via stdin/stdout (JSON-RPC),
while Blender's MCP addon listens on a TCP socket (default port 9876).
This script translates between the two protocols.
"""
import sys
import json
import socket

BLENDER_HOST = 'localhost'
BLENDER_PORT = 9876


def send_to_blender(cmd_type, params=None):
    """Send command to Blender socket server and return response."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((BLENDER_HOST, BLENDER_PORT))

    command = {"type": cmd_type, "params": params or {}}
    sock.sendall(json.dumps(command).encode())

    # Receive response
    response = b""
    sock.settimeout(10)
    try:
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
            try:
                json.loads(response.decode())
                break
            except json.JSONDecodeError:
                continue
    except socket.timeout:
        pass

    sock.close()
    if response:
        return json.loads(response.decode())
    return {"status": "error", "message": "No response from Blender"}


def handle_request(request):
    """Handle a JSON-RPC request from Claude Code."""
    method = request.get("method")
    request_id = request.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "blender-bridge", "version": "1.0"}
            }
        }
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": [
                    {
                        "name": "get_scene_info",
                        "description": "Get detailed information about the current Blender scene",
                        "inputSchema": {"type": "object", "properties": {}, "required": []}
                    },
                    {
                        "name": "execute_blender_code",
                        "description": "Execute Python code in Blender",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "code": {"type": "string", "description": "Python code to execute in Blender"}
                            },
                            "required": ["code"]
                        }
                    }
                ]
            }
        }
    elif method == "tools/call":
        params = request.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name == "get_scene_info":
            result = send_to_blender("get_scene_info")
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        elif tool_name == "execute_blender_code":
            code = arguments.get("code", "")
            result = send_to_blender("execute_code", {"code": code})
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        else:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}}

    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main():
    """Main loop - read JSON-RPC from stdin, write responses to stdout."""
    buffer = ""
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            buffer += line
            while buffer:
                try:
                    request = json.loads(buffer)
                    buffer = ""
                    response = handle_request(request)
                    sys.stdout.write(json.dumps(response) + "\n")
                    sys.stdout.flush()
                except json.JSONDecodeError:
                    break
        except EOFError:
            break
        except Exception as e:
            error_response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(e)}}
            try:
                sys.stdout.write(json.dumps(error_response) + "\n")
                sys.stdout.flush()
            except:
                pass


if __name__ == "__main__":
    main()

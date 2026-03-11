from fastmcp import FastMCP
import httpx
import os

mcp = FastMCP("Fabric Ultimate Web")
# Pulled securely from Render's environment variables
FABRIC_API_KEY = os.environ.get("FABRIC_API_KEY")
BASE_URL = "https://api.fabric.so/v2"
HEADERS = {"X-Api-Key": FABRIC_API_KEY, "Content-Type": "application/json"}

@mcp.tool
def save_note(title: str, content: str, parent_id: str = "@alias::inbox") -> str:
    """Creates a Markdown note or document in Fabric."""
    payload = {"name": title, "text": content, "parentId": parent_id}
    try:
        r = httpx.post(f"{BASE_URL}/notepads", json=payload, headers=HEADERS)
        r.raise_for_status()
        return f"Saved note '{title}'."
    except Exception as e:
        return f"API Error: {str(e)} - {r.text if 'r' in locals() else ''}"

@mcp.tool
def create_folder(name: str, parent_id: str = "@alias::inbox") -> str:
    """Creates a new folder to organize items."""
    payload = {"name": name, "parentId": parent_id}
    try:
        r = httpx.post(f"{BASE_URL}/folders", json=payload, headers=HEADERS)
        r.raise_for_status()
        return f"Created folder '{name}'."
    except Exception as e:
        return f"API Error: {str(e)}"

@mcp.tool
def search_fabric(query: str) -> str:
    """Searches Fabric across all notes, files, bookmarks, and tasks."""
    payload = {"query": query}
    try:
        r = httpx.post(f"{BASE_URL}/search", json=payload, headers=HEADERS)
        r.raise_for_status()
        return str(r.json())
    except Exception as e:
        return f"API Error: {str(e)}"

@mcp.tool
def list_contents(folder_id: str = "@alias::inbox") -> str:
    """Lists all items (notes, bookmarks, tasks) inside a specific folder or inbox."""
    payload = {"parentId": folder_id}
    try:
        r = httpx.post(f"{BASE_URL}/resources/filter", json=payload, headers=HEADERS)
        r.raise_for_status()
        return str(r.json())
    except Exception as e:
        return f"API Error: {str(e)}"

@mcp.tool
def create_task(title: str, description: str = "", priority: str = "Medium", parent_id: str = "@alias::inbox") -> str:
    """Creates a new task in Fabric with an optional description and priority."""
    payload = {"title": title, "description": description, "priority": priority, "parentId": parent_id}
    try:
        r = httpx.post(f"{BASE_URL}/tasks", json=payload, headers=HEADERS)
        r.raise_for_status()
        return f"Created task '{title}'."
    except Exception as e:
        return f"API Error: {str(e)} - {r.text if 'r' in locals() else ''}"

@mcp.tool
def save_bookmark(url: str, name: str = "", parent_id: str = "@alias::inbox") -> str:
    """Saves a web link / bookmark to Fabric."""
    payload = {"url": url, "name": name, "parentId": parent_id}
    try:
        r = httpx.post(f"{BASE_URL}/bookmarks", json=payload, headers=HEADERS)
        if r.status_code == 404:
            r = httpx.post(f"{BASE_URL}/links", json=payload, headers=HEADERS)
        r.raise_for_status()
        return f"Saved bookmark '{url}'."
    except Exception as e:
        return f"API Error: {str(e)} - {r.text if 'r' in locals() else ''}"

if __name__ == "__main__":
    # Dynamically binds to the port Render assigns at launch
    port = int(os.environ.get("PORT", 8000))
    mcp.run(transport="sse", host="0.0.0.0", port=port)

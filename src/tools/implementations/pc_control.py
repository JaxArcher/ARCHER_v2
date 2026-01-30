"""
PC Control Tools Implementation.
Note: Logic is mocked for Phase 3 verification.
Actual integration (pyautogui, psutil) will be added in later refinement.
"""

from typing import Dict, Any, List
from src.tools.base import Tool
from src.tools.registry import get_tool_registry

# --- Implementation Helper Functions (Mocked) ---

def pc_launch_app(args: Dict[str, Any]) -> str:
    app_name = args.get("app_name")
    return f"Launched application: {app_name}"

def pc_close_app(args: Dict[str, Any]) -> str:
    app_name = args.get("app_name")
    return f"Closed application: {app_name}"

def pc_list_apps(args: Dict[str, Any]) -> str:
    return "Running apps: [Chrome, VS Code, Spotify, Docker]"

def pc_screenshot(args: Dict[str, Any]) -> str:
    save_path = args.get("save_path", "screenshot.png")
    return f"Screenshot saved to {save_path}"

def pc_system_info(args: Dict[str, Any]) -> str:
    info_type = args.get("info_type", "all")
    return f"System Info ({info_type}): CPU 12%, RAM 45%, Disk 60%"

def pc_notification(args: Dict[str, Any]) -> str:
    title = args.get("title")
    message = args.get("message")
    return f"Displayed Notification: [{title}] {message}"

# --- Tool Definitions ---

tools_list = [
    Tool(
        name="pc.launch_app",
        category="pc_control",
        description="Launch application by name",
        parameters={"app_name": "string"},
        execute=pc_launch_app
    ),
    Tool(
        name="pc.close_app",
        category="pc_control",
        description="Close running application",
        parameters={"app_name": "string"},
        execute=pc_close_app,
        requires_confirmation=True,
        safety_level=2
    ),
    Tool(
        name="pc.list_running_apps",
        category="pc_control",
        description="List all running applications",
        parameters={},
        execute=pc_list_apps
    ),
    Tool(
        name="pc.screenshot",
        category="pc_control",
        description="Take screenshot",
        parameters={"save_path": "string"},
        execute=pc_screenshot
    ),
    Tool(
        name="pc.system_info",
        category="pc_control",
        description="Get system information",
        parameters={"info_type": "string"},
        execute=pc_system_info
    ),
    Tool(
        name="pc.notification",
        category="pc_control",
        description="Show system notification",
        parameters={"title": "string", "message": "string"},
        execute=pc_notification
    ),
    Tool(
        name="pc.window_manage",
        category="pc_control",
        description="Manage window",
        parameters={"action": "string", "window_id": "string"},
        execute=lambda args: f"Window action '{args.get('action')}' on {args.get('window_id')}"
    ),
    Tool(
        name="pc.volume_control",
        category="pc_control",
        description="Control volume",
        parameters={"action": "string", "level": "integer"},
        execute=lambda args: f"Volume {args.get('action')} to {args.get('level', 'N/A')}"
    ),
    Tool(
        name="pc.brightness_control",
        category="pc_control",
        description="Control brightness",
        parameters={"level": "integer"},
        execute=lambda args: f"Brightness set to {args.get('level')}%"
    ),
    Tool(
        name="pc.power_plan",
        category="pc_control",
        description="Set power plan",
        parameters={"plan": "string"},
        execute=lambda args: f"Power plan set to {args.get('plan')}"
    ),
    Tool(
        name="pc.shutdown",
        category="pc_control",
        description="Shutdown/Restart",
        parameters={"action": "string"},
        execute=lambda args: f"System {args.get('action')} initiated",
        requires_confirmation=True,
        safety_level=3
    ),
    Tool(
        name="pc.clipboard",
        category="pc_control",
        description="Clipboard operations",
        parameters={"action": "string", "content": "string"},
        execute=lambda args: f"Clipboard {args.get('action')}: {args.get('content', '')}"
    ),
    Tool(
        name="pc.keyboard_shortcut",
        category="pc_control",
        description="Send keys",
        parameters={"keys": "string"},
        execute=lambda args: f"Sent keys: {args.get('keys')}"
    ),
    Tool(
        name="pc.mouse_control",
        category="pc_control",
        description="Mouse control",
        parameters={"action": "string", "x": "integer", "y": "integer"},
        execute=lambda args: f"Mouse {args.get('action')} to {args.get('x')},{args.get('y')}"
    ),
    Tool(
        name="pc.lock_screen",
        category="pc_control",
        description="Lock screen",
        parameters={},
        execute=lambda args: "Screen locked"
    )
]

def register_pc_tools():
    registry = get_tool_registry()
    for tool in tools_list:
        registry.register(tool)

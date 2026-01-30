"""
Calendar Tools Implementation.
Note: Logic is mocked for Phase 3 verification.
"""

from typing import Dict, Any, List
from src.tools.base import Tool
from src.tools.registry import get_tool_registry

# --- Implementation Helper Functions (Mocked) ---

def calendar_create(args: Dict[str, Any]) -> str:
    title = args.get("title")
    time = args.get("start_time")
    return f"Created event '{title}' at {time}"

def calendar_get(args: Dict[str, Any]) -> str:
    date = args.get("date")
    return f"Events for {date}: [Meeting A, Lunch]"

def calendar_update(args: Dict[str, Any]) -> str:
    evt_id = args.get("event_id")
    return f"Updated event {evt_id}"

def calendar_delete(args: Dict[str, Any]) -> str:
    evt_id = args.get("event_id")
    return f"Deleted event {evt_id}"

def calendar_free_time(args: Dict[str, Any]) -> str:
    return "Free slots: 10:00, 14:00, 16:30"

def reminder_create(args: Dict[str, Any]) -> str:
    title = args.get("title")
    return f"Reminder set: {title}"

def reminder_list(args: Dict[str, Any]) -> str:
    return "Reminders: [Buy milk, Call Mom]"

def reminder_complete(args: Dict[str, Any]) -> str:
    rid = args.get("reminder_id")
    return f"Completed reminder {rid}"

# --- Tool Definitions ---

tools_list = [
    Tool(
        name="calendar.create_event",
        category="calendar",
        description="Create calendar event",
        parameters={"title": "string", "start_time": "datetime"},
        execute=calendar_create,
        requires_confirmation=True,
        safety_level=1
    ),
    Tool(
        name="calendar.get_schedule",
        category="calendar",
        description="Get schedule",
        parameters={"date": "string"},
        execute=calendar_get
    ),
    Tool(
        name="calendar.update_event",
        category="calendar",
        description="Update event",
        parameters={"event_id": "string"},
        execute=calendar_update,
        requires_confirmation=True,
        safety_level=1
    ),
    Tool(
        name="calendar.delete_event",
        category="calendar",
        description="Delete event",
        parameters={"event_id": "string"},
        execute=calendar_delete,
        requires_confirmation=True,
        safety_level=2
    ),
    Tool(
        name="calendar.find_free_time",
        category="calendar",
        description="Find free time",
        parameters={"date": "string"},
        execute=calendar_free_time
    ),
    Tool(
        name="reminder.create",
        category="calendar",
        description="Create reminder",
        parameters={"title": "string"},
        execute=reminder_create
    ),
    Tool(
        name="reminder.list",
        category="calendar",
        description="List reminders",
        parameters={},
        execute=reminder_list
    ),
    Tool(
        name="reminder.complete",
        category="calendar",
        description="Complete reminder",
        parameters={"reminder_id": "string"},
        execute=reminder_complete
    )
]

def register_calendar_tools():
    registry = get_tool_registry()
    for tool in tools_list:
        registry.register(tool)

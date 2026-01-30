"""
Health Tools Implementation.
Note: Logic is mocked for Phase 3 verification.
"""

from typing import Dict, Any, List
from src.tools.base import Tool
from src.tools.registry import get_tool_registry

# --- Implementation Helper Functions (Mocked) ---

def health_track_nutrition(args: Dict[str, Any]) -> str:
    item = args.get("item")
    qty = args.get("quantity")
    return f"Logged nutrition: {qty} of {item}"

def health_log_exercise(args: Dict[str, Any]) -> str:
    etype = args.get("exercise_type")
    mins = args.get("duration_minutes")
    return f"Logged exercise: {mins}m of {etype}"

def health_track_sleep(args: Dict[str, Any]) -> str:
    hours = args.get("hours", 8)
    return f"Logged sleep: {hours} hours"

def health_analyze_posture(args: Dict[str, Any]) -> str:
    return "Posture Analysis: Slouching detected (Confidence: 85%)"

# --- Tool Definitions ---

tools_list = [
    Tool(
        name="health.track_nutrition",
        category="health",
        description="Log food/drink",
        parameters={"item": "string", "quantity": "string"},
        execute=health_track_nutrition
    ),
    Tool(
        name="health.log_exercise",
        category="health",
        description="Log workout",
        parameters={"exercise_type": "string", "duration_minutes": "integer"},
        execute=health_log_exercise
    ),
    Tool(
        name="health.track_sleep",
        category="health",
        description="Log sleep",
        parameters={"hours": "number"},
        execute=health_track_sleep
    ),
    Tool(
        name="health.analyze_posture",
        category="health",
        description="Analyze posture",
        parameters={},
        execute=health_analyze_posture
    ),
    # Add placeholders for remaining health tools to reach ~12
    Tool(name="health.calculate_nutrition", category="health", description="Get nutrition info", parameters={"item": "string"}, execute=lambda a: f"Calories: 200"),
    Tool(name="health.track_water", category="health", description="Log water", parameters={"amount_ml": "integer"}, execute=lambda a: f"Water: {a.get('amount_ml')}ml"),
    Tool(name="health.get_sitting_time", category="health", description="Get sitting time", parameters={}, execute=lambda a: "Sitting: 45m"),
    Tool(name="health.analyze_form", category="health", description="Analyze exercise form", parameters={"exercise_type": "string"}, execute=lambda a: "Form: Good"),
    Tool(name="health.mood_log", category="health", description="Log mood", parameters={"mood": "string"}, execute=lambda a: f"Mood: {a.get('mood')}"),
    Tool(name="health.symptom_log", category="health", description="Log symptoms", parameters={"symptom": "string"}, execute=lambda a: f"Symptom: {a.get('symptom')}"),
    Tool(name="health.medication_reminder", category="health", description="Med reminder", parameters={"med": "string"}, execute=lambda a: "Reminder set"),
    Tool(name="health.fitness_tracker_sync", category="health", description="Sync tracker", parameters={"device": "string"}, execute=lambda a: "Synced")
]

def register_health_tools():
    registry = get_tool_registry()
    for tool in tools_list:
        registry.register(tool)

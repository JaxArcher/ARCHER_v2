"""
Finance Tools Implementation.
Note: Logic is mocked for Phase 3 verification.
"""

from typing import Dict, Any, List
from src.tools.base import Tool
from src.tools.registry import get_tool_registry

# --- Implementation Helper Functions (Mocked) ---

def finance_balance(args: Dict[str, Any]) -> str:
    return "Balance: $12,450.00"

def finance_transactions(args: Dict[str, Any]) -> str:
    return "Transactions: [- $45 Grocery, - $12 Netflix, + $5000 Salary]"

def finance_budget(args: Dict[str, Any]) -> str:
    return "Budget Status: Dining (80% used), Groceries (40% used)"

# --- Tool Definitions ---

tools_list = [
    Tool(name="finance.get_balance", category="finance", description="Get balance", parameters={}, execute=finance_balance),
    Tool(name="finance.list_transactions", category="finance", description="List transactions", parameters={}, execute=finance_transactions),
    Tool(name="finance.categorize_transaction", category="finance", description="Categorize txn", parameters={"txn_id": "string"}, execute=lambda a: "Categorized"),
    Tool(name="finance.spending_by_category", category="finance", description="Spending breakdown", parameters={}, execute=lambda a: "Food: $400, Rent: $2000"),
    Tool(name="finance.budget_status", category="finance", description="Check budget", parameters={}, execute=finance_budget),
    Tool(name="finance.set_budget", category="finance", description="Set budget", parameters={"category": "string", "amount": "number"}, execute=lambda a: "Budget set", requires_confirmation=True, safety_level=1),
    Tool(name="finance.recurring_payments", category="finance", description="List subscriptions", parameters={}, execute=lambda a: "Netflix, Spotify"),
    Tool(name="finance.spending_forecast", category="finance", description="Forecast spending", parameters={}, execute=lambda a: "Forecast: $3000"),
    Tool(name="finance.emergency_fund_status", category="finance", description="Check emergency fund", parameters={}, execute=lambda a: "Fund: 6 months"),
    Tool(name="finance.unusual_spending_check", category="finance", description="Check fraud", parameters={}, execute=lambda a: "No unusual spending"),
    Tool(name="finance.bill_reminder", category="finance", description="Bill reminder", parameters={"bill": "string"}, execute=lambda a: "Reminder set"),
    Tool(name="finance.savings_goal", category="finance", description="Track savings", parameters={"goal": "string"}, execute=lambda a: "Goal: 45%"),
    Tool(name="finance.create_savings_goal", category="finance", description="New goal", parameters={"goal": "string"}, execute=lambda a: "Created"),
    Tool(name="finance.cost_of_habit", category="finance", description="Analyze habit cost", parameters={"habit": "string"}, execute=lambda a: "Cost: $1200/yr"),
    Tool(name="finance.subscription_audit", category="finance", description="Audit subs", parameters={}, execute=lambda a: "Audit complete")
]

def register_finance_tools():
    registry = get_tool_registry()
    for tool in tools_list:
        registry.register(tool)

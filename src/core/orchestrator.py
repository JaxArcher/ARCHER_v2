"""Basic LangGraph orchestrator for ARCHER Phase 1"""

from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
import operator
from pathlib import Path

from ..agents.agent_loader import AgentLoader
from ..agents.agent_config import AgentConfig


class AgentState(TypedDict):
    """State for agent graph"""
    messages: Annotated[List[BaseMessage], operator.add]
    current_agent: str
    next_agent: str


class Orchestrator:
    """
    Basic LangGraph orchestrator for ARCHER
    
    Phase 1 implementation with simple routing to test agent.
    Full multi-agent routing will be implemented in Phase 2.
    """
    
    def __init__(self, db_path: str, agent_configs_dir: str, ollama_host: str = "http://localhost:11434"):
        """
        Initialize orchestrator
        
        Args:
            db_path: Path to SQLite database for checkpointing
            agent_configs_dir: Directory containing agent YAML configs
            ollama_host: Ollama server URL
        """
        self.checkpointer = MemorySaver()
        
        # Ollama configuration
        self.ollama_host = ollama_host
        
        # Load agent configurations
        agent_loader = AgentLoader(Path(agent_configs_dir))
        self.agent_configs = agent_loader.load_all_agents()
        
        if not self.agent_configs:
            raise ValueError("No agent configurations loaded!")
        
        # For Phase 1, use first available agent as test agent
        self.test_agent_name = list(self.agent_configs.keys())[0]
        self.test_agent_config = self.agent_configs[self.test_agent_name]
        
        print(f"✓ Orchestrator initialized with test agent: {self.test_agent_name}")
        
        # Build LangGraph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build simple LangGraph for Phase 1
        
        Graph: START -> triage -> test_agent -> END
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("triage", self._triage_node)
        workflow.add_node("test_agent", self._test_agent_node)
        
        # Set entry point
        workflow.set_entry_point("triage")
        
        # Add routing edges
        workflow.add_conditional_edges(
            "triage",
            self._route_from_triage,
            {
                "test_agent": "test_agent",
                "end": END
            }
        )
        
        # Test agent goes to END
        workflow.add_edge("test_agent", END)
        
        # Compile with checkpointer
        compiled = workflow.compile(checkpointer=self.checkpointer)
        
        print("✓ LangGraph compiled successfully")
        
        return compiled
    
    def _triage_node(self, state: AgentState) -> AgentState:
        """
        Triage node - routes to appropriate agent
        
        Phase 1: Always route to test agent
        Future phases: Intelligent routing based on message content
        """
        # Phase 1: Simple routing
        state["next_agent"] = "test_agent"
        return state
    
    def _route_from_triage(self, state: AgentState) -> str:
        """Determine next step from triage"""
        next_agent = state.get("next_agent")
        
        if next_agent == "test_agent":
            return "test_agent"
        else:
            return "end"
    
    def _test_agent_node(self, state: AgentState) -> AgentState:
        """
        Test agent node - responds using Ollama LLM
        
        This node demonstrates basic agent functionality for Phase 1
        """
        # Get test agent configuration
        config = self.test_agent_config
        
        # Initialize Ollama LLM
        llm = ChatOllama(
            model=config.llm.model,
            temperature=config.llm.temperature,
            base_url=self.ollama_host
        )
        
        # Prepare messages with system prompt
        messages = [SystemMessage(content=config.system_prompt)] + state["messages"]
        
        # Invoke LLM
        try:
            response = llm.invoke(messages)
            
            # Add response to state
            state["messages"].append(response)
            state["current_agent"] = self.test_agent_name
            
            print(f"✓ {config.display_name} responded")
            
        except Exception as e:
            error_msg = f"Error invoking LLM: {str(e)}"
            print(f"✗ {error_msg}")
            state["messages"].append(AIMessage(content=f"I apologize, but I encountered an error: {error_msg}"))
            state["current_agent"] = self.test_agent_name
        
        return state
    
    def invoke(self, user_message: str, thread_id: str = "default") -> dict:
        """
        Invoke orchestrator with user message
        
        Args:
            user_message: User's message text
            thread_id: Thread ID for conversation persistence
            
        Returns:
            Final state dictionary
        """
        # Create initial state
        initial_state = {
            "messages": [HumanMessage(content=user_message)],
            "current_agent": None,
            "next_agent": None
        }
        
        # Configure with thread_id for checkpointing
        config = {"configurable": {"thread_id": thread_id}}
        
        # Invoke graph
        final_state = self.graph.invoke(initial_state, config)
        
        return final_state
    
    def get_response(self, user_message: str, thread_id: str = "default") -> str:
        """
        Get text response from orchestrator
        
        Args:
            user_message: User's message
            thread_id: Thread ID for conversation
            
        Returns:
            Agent's response text
        """
        final_state = self.invoke(user_message, thread_id)
        
        # Get last message (should be AI response)
        if final_state["messages"]:
            last_message = final_state["messages"][-1]
            return last_message.content
        else:
            return "No response generated."


def main():
    """Test orchestrator standalone"""
    import sys
    from pathlib import Path
    
    # Add project root to path
    project_root = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root))
    
    print("ARCHER Orchestrator Test")
    print("=" * 50)
    
    # Initialize orchestrator
    print("\nInitializing orchestrator...")
    orch = Orchestrator(
        db_path="data/sqlite/archer.db",
        agent_configs_dir="config/agents"
    )
    
    # Test conversation
    print("\nTesting conversation:")
    print("-" * 50)
    
    test_messages = [
        "Hello! What is 2+2?",
        "What is the capital of France?",
        "Thank you!"
    ]
    
    for msg in test_messages:
        print(f"\nUser: {msg}")
        response = orch.get_response(msg, thread_id="test_thread")
        print(f"Agent: {response}")
    
    print("\n" + "=" * 50)
    print("✅ Orchestrator test complete!")


if __name__ == "__main__":
    main()

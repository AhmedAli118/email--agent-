from typing import TypedDict, List, Literal
from langgraph.graph import START, END, StateGraph
from langgraph.types import Command

# -----------------------------
# تعريف الحالة
# -----------------------------
class EmailClassification(TypedDict):
    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str

class EmailAgentState(TypedDict):
    email_content: str
    sender_email: str
    email_id: str
    classification: EmailClassification | None
    ticket_id: str | None
    search_results: list[str] | None
    customer_history: dict | None
    draft_response: str | None

# -----------------------------
# Nodes
# -----------------------------
def read_email(state: EmailAgentState) -> EmailAgentState:
    print(f"Reading email from {state['sender_email']}")
    return state

def classify_intent(state: EmailAgentState) -> EmailAgentState:
    # Dummy classification لتجنب استخدام OpenAI
    print("Classifying intent (dummy)...")
    classification = {
        "intent": "question",
        "urgency": "low",
        "topic": "general",
        "summary": "This is a dummy classification"
    }
    state["classification"] = classification
    return state

def search_documentation(state: EmailAgentState) -> EmailAgentState:
    print("Searching documentation (dummy)...")
    state["search_results"] = [
        "Doc 1: Example info",
        "Doc 2: Example info",
        "Doc 3: Example info"
    ]
    return state

def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    print("Creating bug ticket (dummy)...")
    state["ticket_id"] = "BUG_123456"
    return state

def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    print("Generating draft response (dummy)...")
    context = "\n".join(state.get("search_results", []))
    draft = f"Hi! Regarding your email: {state['email_content']}\n{context}"
    state["draft_response"] = draft

    # Routing logic based on urgency
    goto = "send_reply" if state["classification"]["urgency"] in ["low", "medium"] else "human_review"
    return Command(update={"draft_response": draft}, goto=goto)

def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    print("Human review (simulated) approved automatically.")
    return Command(update={}, goto="send_reply")

def send_reply(state: EmailAgentState) -> EmailAgentState:
    print(f"Sending reply: {state.get('draft_response', '')[:60]}...")
    return state

# -----------------------------
# Build the graph
# -----------------------------
builder = StateGraph(EmailAgentState)
builder.add_node("read_email", read_email)
builder.add_node("classify_intent", classify_intent)
builder.add_node("search_documentation", search_documentation)
builder.add_node("bug_tracking", bug_tracking)
builder.add_node("write_response", write_response)
builder.add_node("human_review", human_review)
builder.add_node("send_reply", send_reply)

# Edges
builder.add_edge(START, "read_email")
builder.add_edge("read_email", "classify_intent")
builder.add_edge("classify_intent", "search_documentation")
builder.add_edge("classify_intent", "bug_tracking")
builder.add_edge("search_documentation", "write_response")
builder.add_edge("bug_tracking", "write_response")
builder.add_edge("write_response", "human_review")
builder.add_edge("human_review", "send_reply")
builder.add_edge("send_reply", END)

# Compile graph locally (no LangSmith)
app = builder.compile()

# -----------------------------
# Test run
# -----------------------------
initial_state = {
    "email_content": "I was charged twice for my subscription!",
    "sender_email": "customer@example.com",
    "email_id": "email_123",
    "classification": None,
    "ticket_id": None,
    "search_results": None,
    "customer_history": None,
    "draft_response": None
}

result = app.invoke(initial_state, config={})
print("Workflow finished ✅")

# AI Financial Advisor - Specification

**Version:** 3.0
**Last Updated:** January 2026

---

## Executive Summary

The AI Financial Advisor is an intelligent agent integrated into the Moni personal finance platform. It helps users understand their spending, analyze trends, and make budgeting decisions through natural conversation.

### Key Capabilities

- Transaction search and lookup
- Spending analysis and summarization
- Trend identification over time
- Budget guidance and scenario exploration
- Recurring transaction detection

### Non-Goals

- Investment recommendations
- Tax advice or optimization
- Debt payoff strategies
- Portfolio management
- Income prediction

---

## Design Philosophy

Based on [Anthropic's principles for building effective agents](https://www.anthropic.com/engineering/building-effective-agents):

1. **Start simple, add complexity only when needed** - Use workflows for predictable queries; reserve agentic loops for complex multi-step analysis.

2. **Ground truth from environment** - The agent observes actual tool results before deciding next steps, not hypothetical outcomes.

3. **Tool quality matters** - Well-designed tools with clear schemas, examples, and error messages are as important as prompts.

4. **Transparency** - Show users what the agent is doing (planning, executing, observing).

5. **Stopping conditions** - Maximum iterations and graceful degradation prevent infinite loops.

6. **Human in the loop** - Request clarification when intent is ambiguous rather than guessing.

---

## Architecture

### Workflow with Observation Gate

The agent uses a workflow-based architecture with an **observation gate** that allows it to react to actual tool results. This is more controlled than a full agentic loop while still being responsive.

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Query                                │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│              Phase 1: Intent Classification (temp=0)             │
│  Model: gpt-4o-mini                                             │
│  • Classify mode (spend_lookup, spend_summary, trend_analysis)  │
│  • Extract constraints (dates, categories, amounts, merchants)  │
│  • Returns structured JSON with confidence score                │
│  • Flag if query may need observation-based follow-up           │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│              Phase 2: Tool Planning (temp=0)                     │
│  Model: gpt-4o-mini                                             │
│  • Generate executable tool call sequence (max 3 tools)         │
│  • Select minimum tools needed to answer the question           │
│  • Native function calling format (not JSON parsing)            │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│              Tool Execution (Deterministic)                      │
│  • Execute tools in parallel where independent                  │
│  • All arithmetic/statistics computed here (not by LLM)         │
│  • Returns structured JSON results                              │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│          Phase 3: Result Observation Gate (temp=0)               │
│  Model: gpt-4o-mini                                             │
│  • Evaluate: Are results sufficient to answer the question?     │
│  • Decision options:                                            │
│    → PROCEED: Results sufficient, go to synthesis               │
│    → FOLLOW_UP: Need one additional tool based on results       │
│    → CLARIFY: Results ambiguous, ask user for guidance          │
│  • Max 1 follow-up tool to prevent loops                        │
└─────────────────────────────────────────────────────────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                    ▼
    [FOLLOW_UP]           [PROCEED]            [CLARIFY]
          │                    │                    │
    Execute 1 tool             │           Return clarification
          │                    │              question to user
          └────────────────────┤
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│             Phase 4: Response Synthesis (temp=0.3)               │
│  Model: gpt-4o (or synthesis_model)                             │
│  • Generate user-facing response from ALL tool results          │
│  • Warm, supportive tone; no directives ("you should...")       │
│  • Only uses numbers from tool results (numerical integrity)    │
│  • Stream response progressively for better UX                  │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Response Validation                           │
│  • Verify all numbers trace to tool results                     │
│  • Check for prohibited phrases                                  │
│  • Flag validation failures for review                          │
└─────────────────────────────────────────────────────────────────┘
```

### Key Innovation: Observation Gate

The observation gate is what distinguishes this from a fixed workflow. After tool execution, the agent examines actual results and can make an informed decision:

| Decision | When to Use | Example |
|----------|-------------|---------|
| `PROCEED` | Results contain enough data to answer | Stats returned with valid totals |
| `FOLLOW_UP` | Results suggest additional data needed | "Highest category is Travel, user wants those transactions" |
| `CLARIFY` | Results are ambiguous or query was misunderstood | Category not found, unclear date range |

**Follow-up Scenarios:**

```
User: "What's my biggest expense category and show me those transactions?"

Phase 2 (Plan):     get_transaction_stats(group_by="category")
Phase 3 (Execute):  Returns {categories: [{name: "Travel", total: $2,340}, ...]}
Phase 4 (Observe):  FOLLOW_UP - need transactions for "Travel"
Follow-up Tool:     search_transactions(category="Travel")
Phase 5 (Synth):    "Travel is your largest category at $2,340. Here are those transactions..."
```

**Self-Correction Scenarios:**

```
User: "How much did I spend on food?"

Phase 2 (Plan):     get_transaction_stats(category="Food")
Phase 3 (Execute):  Returns {error: "Category 'Food' not found"}
Phase 4 (Observe):  FOLLOW_UP - try related categories
Follow-up Tool:     get_transaction_stats(category="Groceries") + get_transaction_stats(category="Restaurants")
Phase 5 (Synth):    "I didn't find a 'Food' category, but you spent $X on Groceries and $Y on Restaurants..."
```

### Module Structure

| File | Purpose |
|------|---------|
| `agent.py` | `AgentService` class with observation gate architecture, session management |
| `agent_models.py` | Dataclasses: `AgentMode`, `IntentResult`, `ToolPlan`, `ObservationResult`, `SessionState` |
| `agent_prompts.py` | Prompt templates for all phases including observation |
| `agent_tools.py` | `TransactionTools` class with tool implementations |

### Native Tool Calling

The agent uses OpenAI's native function calling format rather than custom JSON parsing:

```python
# Tool definitions in OpenAI format
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_transactions",
            "description": "Find and list specific transactions",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Free-text search"},
                    "category": {"type": "string", "enum": ["Groceries", "Travel", ...]},
                    "start_date": {"type": "string", "format": "date"},
                    ...
                }
            }
        }
    },
    ...
]

# LLM call with tool_choice
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,
    tool_choice="auto"  # Let model decide which tools to call
)

# Extract tool calls from response
tool_calls = response.choices[0].message.tool_calls
```

**Benefits of native tool calling:**
- More reliable tool invocation (structured outputs)
- Better error messages from the API
- No JSON parsing errors or malformed responses
- Cleaner separation of tool execution

### Transparency: Exposing Agent State

Users can optionally see what the agent is doing via response metadata:

```json
{
  "response": "In December 2025, you spent $892.34 on groceries...",
  "metadata": {
    "intent": "spend_summary",
    "confidence": 0.95,
    "tools_called": [
      {"name": "get_transaction_stats", "status": "success"}
    ],
    "observation_decision": "PROCEED",
    "latency_ms": 1240
  }
}
```

This builds trust and helps users understand when to rephrase their questions.

### Parallel Tool Execution

When tools are independent (don't depend on each other's results), they execute in parallel:

```python
# Sequential (dependent)
stats = get_transaction_stats(category="Travel")
transactions = search_transactions(category="Travel", limit=stats["count"])

# Parallel (independent)
results = await asyncio.gather(
    get_transaction_stats(category="Groceries"),
    get_transaction_stats(category="Travel"),
    get_transaction_stats(category="Restaurants")
)
```

---

## Supported Modes

| Mode | Description | Example Queries |
|------|-------------|-----------------|
| `spend_lookup` | Find and list specific transactions | "Show me my Amazon purchases last month" |
| `spend_summary` | Totals, averages, breakdowns by category | "How much did I spend on groceries in Q4?" |
| `trend_analysis` | Compare spending across time periods | "Is my dining out spending going up?" |
| `budget_guidance` | Interpret patterns, explore scenarios | "If I cut subscriptions by half, how much would I save?" |
| `clarification` | Request is ambiguous; agent asks for details | — |
| `out_of_scope` | Request falls outside supported capabilities | "Should I buy Tesla stock?" |

---

## Tool Definitions

### search_transactions

Find and list specific transactions.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | No | Free-text search (merchant name, memo) |
| `category` | string | No | Category filter |
| `start_date` | string | No | YYYY-MM-DD format |
| `end_date` | string | No | YYYY-MM-DD format |
| `min_amount` | number | No | Minimum transaction amount |
| `max_amount` | number | No | Maximum transaction amount |
| `limit` | integer | No | Max results (default: 50, max: 200) |
| `sort_by` | string | No | `date`, `amount`, `merchant` |
| `sort_order` | string | No | `asc` or `desc` |

### get_transaction_stats

Compute statistical summaries over transactions.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `category` | string | No | Category filter |
| `start_date` | string | No | Inclusive start date |
| `end_date` | string | No | Inclusive end date |
| `group_by` | string | No | `category`, `merchant`, `month` |

**Returns:** total_amount, transaction_count, average_amount, breakdown by group

### get_spending_trends

Analyze spending changes over time.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `category` | string | No | Category to analyze |
| `period_type` | string | Yes | `week`, `month`, `quarter` |
| `num_periods` | integer | No | Periods to compare (default: 3) |
| `end_date` | string | No | End of analysis window |

**Returns:** period totals, trend direction, percentage change

### get_recurring_transactions

Detect subscriptions and recurring bills.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `min_occurrences` | integer | No | Minimum occurrences (default: 2) |
| `amount_tolerance` | float | No | Amount variance tolerance |
| `category` | string | No | Category filter |

**Returns:** recurring items with frequency, average amount, estimated annual cost

### get_category_list

Return available spending categories.

**Returns:** category IDs, display names, transaction counts

### get_account_list

Return linked financial accounts (derived from bank data).

**Returns:** bank names with transaction counts

---

## Core Design Principles

### Numerical Integrity

The LLM never performs arithmetic. All calculations are executed by deterministic tools. The advisor only references numbers explicitly returned in tool results.

### Data Authority

All financial data originates from platform tools. The LLM never invents, estimates, or interpolates values.

### Advisory Posture

Responses frame insights as options and observations—not commands or recommendations. Users retain full autonomy.

**Prohibited Phrases:**
- "You should..."
- "You must..."
- "I recommend..."
- "The best option is..."
- "You need to..."
- "Guaranteed"
- "Optimal"

### Auditability

Every numeric claim must trace to a specific tool result. Responses should be reproducible given the same inputs.

---

## Session Management

### Session State

| Field | Description |
|-------|-------------|
| `session_id` | Unique session identifier |
| `user_id` | Authenticated user ID |
| `messages` | Array of user/assistant message pairs (last 10) |
| `tool_results_cache` | Recent tool results (5-minute TTL) |
| `request_timestamps` | Rate limiting (30 requests/minute) |

### Context Resolution

When a query references prior context ("that category", "those transactions"):
1. Inject relevant prior tool results into planner context
2. Resolve pronouns to specific entities
3. If ambiguous, generate clarification response

---

## Error Handling

The observation gate enables more intelligent error recovery:

| Error Type | Old Behavior | New Behavior (via Observation Gate) |
|------------|--------------|-------------------------------------|
| No matching transactions | Generic "no results" message | Check if typo/suggest similar categories |
| Category not found | Fail and apologize | Try related categories automatically |
| Ambiguous request | Guess at intent | Ask specific clarifying question |
| Tool execution failure | Retry once blindly | Analyze error, try alternative approach |
| Empty results | "I couldn't find anything" | Suggest broadening date range or removing filters |

### Observation-Based Recovery Examples

**Category Correction:**
```
User: "How much on food?"
Tool: get_transaction_stats(category="Food") → Error: not found
Observation: FOLLOW_UP with get_category_list()
Discovery: Categories include "Groceries", "Restaurants"
Recovery: get_transaction_stats for both, combine results
Response: "I didn't find a 'Food' category, but you spent $450 on Groceries and $320 on Restaurants."
```

**Date Range Expansion:**
```
User: "Show my Costco purchases"
Tool: search_transactions(query="Costco", start_date=this_month) → 0 results
Observation: FOLLOW_UP with broader date range
Recovery: search_transactions(query="Costco", start_date=6_months_ago)
Response: "No Costco purchases this month, but here are your purchases from the past 6 months..."
```

### Stopping Conditions

To prevent infinite loops or excessive API calls:

| Condition | Limit | Action |
|-----------|-------|--------|
| Max tools per query | 4 (3 initial + 1 follow-up) | Force synthesis with available data |
| Max observation iterations | 1 | PROCEED even if results imperfect |
| LLM timeouts | 30 seconds per call | Return graceful error message |
| Rate limit | 30 requests/minute | Queue or reject with explanation |

### Out-of-Scope Responses

**Investment questions:** "I focus on budgeting and spending analysis. For investment guidance, you might want to consult a financial advisor."

**Tax questions:** "Tax situations can be complex. I'd suggest consulting a tax professional. Is there anything about your spending patterns I can help with?"

**Debt strategy:** "Debt management depends on many personal factors. I can show you your spending patterns, but for payoff strategies, a financial counselor could help."

---

## Quick Reference

### API Endpoint

```bash
POST /api/v1/assistant
Content-Type: application/json

{
  "message": "How much did I spend on groceries last month?",
  "user_id": "default"
}
```

### Response Format

```json
{
  "response": "In December 2025, you spent $892.34 on groceries across 12 transactions..."
}
```

### Common Query Patterns

| User Intent | Tool Selection |
|-------------|----------------|
| "Show me X transactions" | `search_transactions` |
| "How much on X" | `get_transaction_stats` |
| "Compare X to Y" | `get_transaction_stats` (multiple calls) |
| "Spending trend for X" | `get_spending_trends` |
| "What categories exist" | `get_category_list` |
| "My subscriptions" | `get_recurring_transactions` |

### Model Configuration

```python
# Intent Classifier (LLM #1)
{"model": "gpt-4o-mini", "temperature": 0, "max_tokens": 500}

# Tool Planner (LLM #2)
{"model": "gpt-4o-mini", "temperature": 0, "max_tokens": 800}

# Advisor Synthesizer (LLM #3)
{"model": "gpt-4o", "temperature": 0.3, "max_tokens": 1500, "stream": True}
```

### AI Provider Configuration

The agent reads AI provider settings from user profile preferences:

```json
{
  "preferences": {
    "ai_provider": {
      "url": "https://api.openai.com/v1",
      "authorization": "sk-...",
      "model": "gpt-4o-mini",
      "synthesis_model": "gpt-4o"
    }
  }
}
```

Falls back to environment variables: `OPENAI_API_KEY`, `OPENAI_MODEL`, or Ollama at `localhost:11434`.

---

## Data Models

### IntentResult

```python
@dataclass
class IntentResult:
    mode: AgentMode                  # spend_lookup, spend_summary, etc.
    confidence: float                # 0.0-1.0
    requires_prior_context: bool
    constraints: Constraints         # query, category, time_range, etc.
    may_need_followup: bool          # NEW: Flag if observation gate likely needed
    clarification_needed: str | None
    out_of_scope_reason: str | None
```

### ToolPlan

```python
@dataclass
class ToolPlan:
    tool_calls: list[ToolCall]  # Max 3 tools initially
    reasoning: str
    parallel_execution: bool    # NEW: Can these tools run in parallel?
```

### ObservationResult (NEW)

```python
@dataclass
class ObservationDecision(Enum):
    PROCEED = "proceed"      # Results sufficient, go to synthesis
    FOLLOW_UP = "follow_up"  # Need additional tool based on results
    CLARIFY = "clarify"      # Ask user for clarification

@dataclass
class ObservationResult:
    decision: ObservationDecision
    reasoning: str
    follow_up_tool: ToolCall | None  # Only if decision == FOLLOW_UP
    clarification_question: str | None  # Only if decision == CLARIFY
```

### ValidationResult

```python
@dataclass
class ValidationResult:
    valid: bool
    reason: str | None
    unauthorized_numbers: set[str]
    prohibited_phrases: list[str]
```

### AgentResponse (NEW)

```python
@dataclass
class AgentResponse:
    response: str
    metadata: ResponseMetadata | None  # Optional transparency data

@dataclass
class ResponseMetadata:
    intent: str
    confidence: float
    tools_called: list[dict]
    observation_decision: str
    latency_ms: int
```

---

## Response Quality Guidelines

### Good Responses

- Answer the user's actual question first
- All numbers traceable to tool results
- Appropriate length (not padded, not terse)
- Acknowledge limitations when present
- Warm, supportive tone

### Anti-Patterns

- Opening with "Great question!"
- Excessive hedging that obscures the answer
- Bullet points when a sentence would suffice
- Performing visible arithmetic ("$500 + $300 = $800")
- Unsolicited advice about spending

### Length Guidelines

| Query Type | Target Length |
|------------|---------------|
| Simple lookup | 2-4 sentences |
| Summary request | 3-6 sentences |
| Trend analysis | 4-8 sentences |
| Budget exploration | 5-10 sentences |
| Clarification | 1-2 sentences |

---

## Example Interactions

### Simple Query (No Observation Needed)

**User:** "How much did I spend on groceries last month?"

**Flow:**
```
Intent:      spend_summary (confidence: 0.98)
Tool Plan:   get_transaction_stats(category="Groceries", start_date="2025-12-01", end_date="2025-12-31")
Observation: PROCEED (results contain totals)
```

**Response:** "In December 2025, you spent $892.34 on groceries across 12 transactions. Your average grocery trip was about $74, with individual purchases ranging from $23 to $156."

### Multi-Step Query (Observation Gate Triggered)

**User:** "What's my biggest expense category? Show me those transactions."

**Flow:**
```
Intent:      spend_summary + spend_lookup (confidence: 0.92, may_need_followup: true)
Tool Plan:   get_transaction_stats(group_by="category")
Execution:   Returns {categories: [{name: "Travel", total: 2340.00}, {name: "Groceries", total: 892.34}, ...]}
Observation: FOLLOW_UP - user wants transactions for top category
Follow-up:   search_transactions(category="Travel", sort_by="amount", sort_order="desc")
```

**Response:** "Your largest expense category is Travel at $2,340. Here are those transactions: Dec 15 - United Airlines $890, Dec 8 - Marriott Hotel $650..."

### Self-Correction (Category Not Found)

**User:** "How much did I spend on food?"

**Flow:**
```
Intent:      spend_summary (confidence: 0.95)
Tool Plan:   get_transaction_stats(category="Food")
Execution:   Returns {error: "Category 'Food' not found"}
Observation: FOLLOW_UP - try related categories
Follow-up:   get_transaction_stats(category="Groceries") + get_transaction_stats(category="Restaurants")
```

**Response:** "I didn't find a 'Food' category specifically, but looking at related spending: you spent $892 on Groceries and $687 on Restaurants last month, totaling $1,579 in food-related expenses."

### Clarification (Ambiguous Query)

**User:** "Compare my spending"

**Flow:**
```
Intent:      clarification (confidence: 0.4)
Observation: CLARIFY - need more specifics
```

**Response:** "I'd be happy to compare your spending! Could you tell me what you'd like to compare? For example: this month vs. last month, one category vs. another, or your spending over the past few months?"

### Trend Analysis

**User:** "Is my dining spending getting worse?"

**Flow:**
```
Intent:      trend_analysis (confidence: 0.97)
Tool Plan:   get_spending_trends(category="Restaurants", period_type="month", num_periods=3)
Observation: PROCEED (trend data available)
```

**Response:** "Your dining spending has increased over the past three months. In October you spent $380, November was $423, and December rose to $687. The December increase was notable—about 62% higher than November."

### Out of Scope

**User:** "Should I put more money in my 401k?"

**Response:** "That's a great question to think about, though it's outside what I can help with—I focus on understanding your spending and budgeting rather than investment decisions. Is there anything about your current spending I can help you explore?"

---

## Testing Requirements

### Evaluation Criteria

| Metric | Target |
|--------|--------|
| Intent classification accuracy | ≥ 95% |
| Tool plan correctness | ≥ 98% |
| Observation decision accuracy | ≥ 90% |
| Response numerical accuracy | 100% |
| Prohibited phrase incidents | 0 |
| Self-correction success rate | ≥ 80% |

### Acceptance Criteria

1. **Numerical integrity:** 100% of numbers trace to tool results
2. **No hallucinated calculations:** Zero LLM-performed arithmetic
3. **Advisory tone:** Zero prohibited phrases
4. **Graceful handling:** Appropriate responses for all error types
5. **Scope boundaries:** Correctly redirects out-of-scope queries
6. **Observation gate:** Correctly decides PROCEED/FOLLOW_UP/CLARIFY
7. **Self-correction:** Recovers from category/date errors appropriately
8. **Stopping conditions:** Never exceeds max tool limit (4)

### Test Scenarios for Observation Gate

| Scenario | Expected Decision | Verification |
|----------|-------------------|--------------|
| Simple stats query | PROCEED | No follow-up tools called |
| Multi-part question | FOLLOW_UP | Additional tool called based on results |
| Category not found | FOLLOW_UP | Falls back to related categories |
| Empty results | FOLLOW_UP or CLARIFY | Either expands search or asks user |
| Ambiguous query | CLARIFY | Returns clarification question |
| Sufficient data | PROCEED | Goes directly to synthesis |

---

## Prompt Templates

### Observation Gate Prompt

```
You are evaluating tool results to decide the next step.

USER QUERY: {user_message}
TOOL RESULTS: {tool_results}

Decide:
- PROCEED: Results are sufficient to answer the user's question
- FOLLOW_UP: Need one more tool call based on what you learned
- CLARIFY: Results are ambiguous; need to ask user for clarification

If FOLLOW_UP, specify exactly one tool call.
If CLARIFY, provide a specific question to ask the user.

Output JSON:
{"decision": "proceed|follow_up|clarify", "reasoning": "...", "follow_up_tool": null|{...}, "clarification": null|"..."}
```

---

## Implementation Roadmap

### Phase 1: Foundation (Current → v3.0)

- [ ] Implement observation gate phase
- [ ] Add `ObservationResult` data model
- [ ] Update `AgentService.process()` with observation logic
- [ ] Add observation prompt to `agent_prompts.py`

### Phase 2: Native Tool Calling

- [ ] Migrate from JSON parsing to OpenAI function calling
- [ ] Update tool definitions to OpenAI format
- [ ] Add parallel execution support for independent tools

### Phase 3: Transparency & UX

- [ ] Add `ResponseMetadata` to API response
- [ ] Implement streaming for synthesis phase
- [ ] Add frontend display for agent state (optional)

### Phase 4: Testing & Refinement

- [ ] Create test suite for observation gate scenarios
- [ ] Benchmark latency impact of additional LLM call
- [ ] Tune observation prompt based on real usage

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 3.0 | Jan 2026 | **Observation gate architecture** - agent can react to tool results, self-correct errors, request clarification. Native tool calling. Transparency metadata. Based on Anthropic's agent building principles. |
| 2.1 | Jan 2026 | Consolidated documentation, added recurring transactions tool |
| 2.0 | Jan 2026 | Major revision: 3-phase architecture, session management, validation |
| 1.0 | — | Initial specification |

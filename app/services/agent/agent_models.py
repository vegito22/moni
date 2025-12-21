"""Data models for the AI Financial Advisor Agent."""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class AgentMode(str, Enum):
    """Supported agent modes."""

    SPEND_LOOKUP = "spend_lookup"
    SPEND_SUMMARY = "spend_summary"
    TREND_ANALYSIS = "trend_analysis"
    BUDGET_GUIDANCE = "budget_guidance"
    CLARIFICATION = "clarification"
    OUT_OF_SCOPE = "out_of_scope"


@dataclass
class TimeRange:
    """Time range constraints."""

    start_date: str | None = None
    end_date: str | None = None
    relative_description: str | None = None


@dataclass
class AmountRange:
    """Amount range constraints."""

    min_amount: float | None = None
    max_amount: float | None = None


@dataclass
class Constraints:
    """Extracted constraints from user query."""

    query: str | None = None
    category: str | None = None
    merchant: str | None = None
    time_range: TimeRange = field(default_factory=TimeRange)
    amount_range: AmountRange = field(default_factory=AmountRange)
    comparison_periods: int | None = None


@dataclass
class IntentResult:
    """Result from intent classification."""

    mode: AgentMode
    confidence: float
    requires_prior_context: bool
    constraints: Constraints
    may_need_followup: bool = False  # Flag if observation gate likely needed
    clarification_needed: str | None = None
    out_of_scope_reason: str | None = None


@dataclass
class ToolCall:
    """A single tool call in the plan."""

    tool_name: str
    arguments: dict[str, Any]
    purpose: str


@dataclass
class ToolPlan:
    """Result from tool planning."""

    tool_calls: list[ToolCall]
    reasoning: str
    parallel_execution: bool = False  # Can these tools run in parallel?


class ObservationDecision(str, Enum):
    """Decision from the observation gate."""

    PROCEED = "proceed"  # Results sufficient, go to synthesis
    FOLLOW_UP = "follow_up"  # Need additional tool based on results
    CLARIFY = "clarify"  # Ask user for clarification


@dataclass
class ObservationResult:
    """Result from the observation gate phase."""

    decision: ObservationDecision
    reasoning: str
    follow_up_tool: ToolCall | None = None  # Only if decision == FOLLOW_UP
    clarification_question: str | None = None  # Only if decision == CLARIFY


@dataclass
class ValidationResult:
    """Result from response validation."""

    valid: bool
    reason: str | None = None
    unauthorized_numbers: set[str] = field(default_factory=set)
    prohibited_phrases: list[str] = field(default_factory=list)


@dataclass
class ConversationMessage:
    """A message in the conversation history."""

    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    tool_results: dict[str, Any] | None = None


@dataclass
class SessionState:
    """Session state for conversation management."""

    session_id: str
    user_id: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    messages: list[ConversationMessage] = field(default_factory=list)
    tool_results_cache: dict[str, Any] = field(default_factory=dict)
    cache_timestamp: datetime | None = None
    # Rate limiting: track request timestamps (sliding window)
    request_timestamps: deque = field(default_factory=lambda: deque(maxlen=100))


@dataclass
class ToolCallMetadata:
    """Metadata about a tool call for transparency."""

    name: str
    status: str  # "success", "error", "skipped"
    duration_ms: int | None = None


@dataclass
class ResponseMetadata:
    """Metadata about the agent's processing for transparency."""

    intent: str
    confidence: float
    tools_called: list[ToolCallMetadata]
    observation_decision: str
    latency_ms: int
    follow_up_used: bool = False


@dataclass
class AgentResponse:
    """Complete response from the agent including optional metadata."""

    response: str
    metadata: ResponseMetadata | None = None


# Prohibited phrases the advisor should never use
PROHIBITED_PHRASES = [
    "you should",
    "you must",
    "the best option is",
    "i recommend",
    "guaranteed",
    "optimal",
    "you need to",
]

"""
AI Financial Advisor Agent - Implementation based on AGENT_SPEC.md v3.0

Architecture (workflow with observation gate):
1. Intent Classification: Classify intent, extract constraints (LLM #1: temp=0)
2. Tool Planning: Generate executable tool call sequence (LLM #2: temp=0)
3. Tool Execution: Execute tools deterministically
4. Observation Gate: Evaluate results, decide PROCEED/FOLLOW_UP/CLARIFY (LLM #3: temp=0)
5. Response Synthesis: Generate user-facing response (LLM #4: temp=0.3)
6. Response Validation: Verify numerical integrity and compliance
"""

import json
import logging
import os
import re
import uuid
from collections.abc import AsyncIterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import openai

from app.repository.base import ProfileRepository, TransactionRepository
from app.services.agent.agent_models import (
    AgentMode,
    AgentResponse,
    AmountRange,
    Constraints,
    ConversationMessage,
    IntentResult,
    ObservationDecision,
    ObservationResult,
    PROHIBITED_PHRASES,
    ResponseMetadata,
    SessionState,
    TimeRange,
    ToolCall,
    ToolCallMetadata,
    ToolPlan,
    ValidationResult,
)
from app.services.agent.agent_prompts import (
    OBSERVATION_GATE_SYSTEM_PROMPT,
    TOOL_PLANNER_SYSTEM_PROMPT,
    get_intent_classification_prompt,
    get_observation_gate_user_prompt,
    get_out_of_scope_response,
    get_synthesis_prompt,
    get_tool_planner_user_prompt,
)
from app.services.agent.agent_tools import TransactionTools


# Configure audit logger
def _setup_audit_logger() -> logging.Logger:
    """Set up structured audit logger for agent interactions."""
    logger = logging.getLogger("agent_audit")
    logger.setLevel(logging.INFO)

    # Create logs directory if needed
    log_dir = Path.home() / ".moni" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # File handler with JSON-like formatting
    log_file = log_dir / "agent_audit.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)

    # JSON formatter
    formatter = logging.Formatter(
        '{"timestamp": "%(asctime)s", "level": "%(levelname)s", %(message)s}'
    )
    file_handler.setFormatter(formatter)

    # Avoid duplicate handlers
    if not logger.handlers:
        logger.addHandler(file_handler)

    return logger


audit_logger = _setup_audit_logger()


class AgentService:
    """
    AI Financial Advisor using observation gate architecture per AGENT_SPEC.md v3.0.

    Architecture:
    1. Intent Classification (LLM #1: temp=0) - Classify intent, extract constraints
    2. Tool Planning (LLM #2: temp=0) - Generate tool call sequence
    3. Tool Execution - Execute tools deterministically
    4. Observation Gate (LLM #3: temp=0) - Evaluate results, decide PROCEED/FOLLOW_UP/CLARIFY
    5. Response Synthesis (LLM #4: temp=0.3) - Generate user-facing response
    6. Response Validation - Verify numerical integrity

    Model Configuration:
    - Uses AI provider settings from user's profile preferences
    - Falls back to OPENAI_API_KEY environment variable
    """

    def __init__(
        self,
        transactions_repo: TransactionRepository,
        profile_repo: ProfileRepository,
        cache_ttl: int = 300,
        rate_limit: int = 30,
    ):
        self.transactions_repo = transactions_repo
        self.profile_repo = profile_repo
        self.tools = TransactionTools(transactions_repo)

        # Session state (in-memory, per-instance)
        self.sessions: dict[str, SessionState] = {}

        # Cache TTL in seconds (default: 5 minutes)
        self.cache_ttl = cache_ttl

        # Rate limiting: requests per minute
        self.rate_limit = rate_limit

        # Client cache: avoid recreating clients for same user
        self._client_cache: dict[str, tuple[openai.Client, str, str]] = {}

    def _get_ai_client(self, user_id: str) -> tuple[openai.Client, str, str]:
        """
        Get OpenAI-compatible client configured from user's profile preferences.

        Returns: (client, model, synthesis_model)
        """
        # Check cache first
        if user_id in self._client_cache:
            return self._client_cache[user_id]

        # Try to get AI provider from user's profile
        profile = self.profile_repo.get(user_id)
        ai_provider = None
        if profile and profile.preferences:
            ai_provider = profile.preferences.get("ai_provider")

        if ai_provider and ai_provider.get("url") and ai_provider.get("authorization"):
            # Use profile settings
            base_url = ai_provider["url"]
            # Normalize URL: remove /chat/completions if present (OpenAI client adds it)
            if base_url.endswith("/chat/completions"):
                base_url = base_url.rsplit("/chat/completions", 1)[0]
            elif base_url.endswith("/"):
                base_url = base_url.rstrip("/")

            client = openai.Client(
                base_url=base_url,
                api_key=ai_provider["authorization"],
            )
            model = ai_provider.get("model", "gpt-4o-mini")
            synthesis_model = ai_provider.get("synthesis_model", model)

            audit_logger.info(
                f'"event": "ai_client_created", "user_id": "{user_id}", '
                f'"provider_url": "{base_url}", "model": "{model}"'
            )
        else:
            # Fallback to environment variables
            openai_api_key = os.getenv("OPENAI_API_KEY")
            if openai_api_key:
                client = openai.Client(api_key=openai_api_key)
                model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
                synthesis_model = os.getenv("OPENAI_SYNTHESIS_MODEL", model)
            else:
                raise ValueError(
                    "No AI provider configured. Either set OPENAI_API_KEY environment variable "
                    "or configure AI provider in your profile settings."
                )

        # Cache the client
        self._client_cache[user_id] = (client, model, synthesis_model)
        return client, model, synthesis_model

    def clear_client_cache(self, user_id: str | None = None) -> None:
        """Clear cached AI client(s). Call when profile settings change."""
        if user_id:
            self._client_cache.pop(user_id, None)
        else:
            self._client_cache.clear()

    def _get_or_create_session(self, user_id: str) -> SessionState:
        """Get existing session or create new one."""
        if user_id not in self.sessions:
            self.sessions[user_id] = SessionState(
                session_id=f"session_{user_id}_{datetime.utcnow().timestamp()}",
                user_id=user_id,
            )
        return self.sessions[user_id]

    def _get_today_date(self) -> str:
        """Get today's date in YYYY-MM-DD format."""
        return datetime.utcnow().strftime("%Y-%m-%d")

    def _is_cache_valid(self, session: SessionState) -> bool:
        """Check if cached tool results are still valid."""
        if session.cache_timestamp is None:
            return False
        elapsed = (datetime.utcnow() - session.cache_timestamp).total_seconds()
        return elapsed < self.cache_ttl

    def _clear_expired_cache(self, session: SessionState) -> None:
        """Clear cache if expired."""
        if not self._is_cache_valid(session):
            session.tool_results_cache = {}
            session.cache_timestamp = None

    def _check_rate_limit(self, session: SessionState) -> bool:
        """
        Check if request is within rate limit.
        Returns True if allowed, False if rate limited.
        """
        now = datetime.utcnow()
        one_minute_ago = now - timedelta(minutes=1)

        # Remove timestamps older than 1 minute
        while session.request_timestamps and session.request_timestamps[0] < one_minute_ago:
            session.request_timestamps.popleft()

        # Check if under limit
        return len(session.request_timestamps) < self.rate_limit

    def _record_request(self, session: SessionState) -> None:
        """Record a request timestamp for rate limiting."""
        session.request_timestamps.append(datetime.utcnow())

    def _log_audit(
        self,
        session_id: str,
        user_id: str,
        user_message: str,
        intent: "IntentResult | None" = None,
        tool_calls: list[dict] | None = None,
        response: str | None = None,
        error: str | None = None,
    ) -> None:
        """Log audit information for the interaction."""
        # Sanitize user message (truncate long messages)
        sanitized_message = user_message[:500] if len(user_message) > 500 else user_message
        sanitized_message = sanitized_message.replace('"', '\\"').replace('\n', ' ')

        # Build log entry
        log_parts = [
            f'"session_id": "{session_id}"',
            f'"user_id": "{user_id}"',
            f'"user_message": "{sanitized_message}"',
        ]

        if intent:
            log_parts.append(f'"intent_mode": "{intent.mode.value}"')
            log_parts.append(f'"intent_confidence": {intent.confidence}')

        if tool_calls:
            tool_summary = [tc.get("tool_name", "unknown") for tc in tool_calls]
            log_parts.append(f'"tools_called": {json.dumps(tool_summary)}')

        if response:
            response_preview = response[:200].replace('"', '\\"').replace('\n', ' ')
            log_parts.append(f'"response_preview": "{response_preview}"')

        if error:
            log_parts.append(f'"error": "{error}"')

        audit_logger.info(", ".join(log_parts))

    # =========================================================================
    # LLM #1: Intent & Constraint Extractor
    # =========================================================================

    def _classify_intent(self, user_message: str, session: SessionState, client: openai.Client, model: str) -> IntentResult:
        """
        Classify user intent and extract constraints.
        Temperature: 0 (deterministic)
        """
        today = self._get_today_date()

        # Build context from recent messages
        recent_context = ""
        if session.messages:
            recent_msgs = session.messages[-6:]  # Last 3 exchanges
            recent_context = "\n".join([
                f"{m.role}: {m.content}" for m in recent_msgs
            ])
            recent_context = f"\nRecent conversation:\n{recent_context}\n"

        system_prompt = get_intent_classification_prompt(today, recent_context)

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0,
                max_tokens=500,
            )

            content = response.choices[0].message.content
            data = self._parse_json(content)

            # Parse into IntentResult
            time_range = TimeRange(
                start_date=data.get("constraints", {}).get("time_range", {}).get("start_date"),
                end_date=data.get("constraints", {}).get("time_range", {}).get("end_date"),
                relative_description=data.get("constraints", {}).get("time_range", {}).get("relative_description"),
            )

            amount_range = AmountRange(
                min_amount=data.get("constraints", {}).get("amount_range", {}).get("min"),
                max_amount=data.get("constraints", {}).get("amount_range", {}).get("max"),
            )

            constraints = Constraints(
                query=data.get("constraints", {}).get("query"),
                category=data.get("constraints", {}).get("category"),
                merchant=data.get("constraints", {}).get("merchant"),
                time_range=time_range,
                amount_range=amount_range,
                comparison_periods=data.get("constraints", {}).get("comparison_periods"),
            )

            return IntentResult(
                mode=AgentMode(data.get("mode", "clarification")),
                confidence=data.get("confidence", 0.5),
                requires_prior_context=data.get("requires_prior_context", False),
                constraints=constraints,
                may_need_followup=data.get("may_need_followup", False),
                clarification_needed=data.get("clarification_needed"),
                out_of_scope_reason=data.get("out_of_scope_reason"),
            )

        except Exception as e:
            # Default to clarification on error
            return IntentResult(
                mode=AgentMode.CLARIFICATION,
                confidence=0.0,
                requires_prior_context=False,
                constraints=Constraints(),
                clarification_needed=f"I had trouble understanding your request. Could you rephrase it?",
            )

    # =========================================================================
    # LLM #2: Tool Planner
    # =========================================================================

    def _plan_tools(self, intent: IntentResult, user_message: str, client: openai.Client, model: str) -> ToolPlan:
        """
        Generate executable tool call sequence.
        Temperature: 0 (deterministic)
        """
        # Handle special modes that don't need tools
        if intent.mode == AgentMode.CLARIFICATION:
            return ToolPlan(tool_calls=[], reasoning="Need clarification from user")

        if intent.mode == AgentMode.OUT_OF_SCOPE:
            return ToolPlan(tool_calls=[], reasoning="Request is out of scope")

        system_prompt = TOOL_PLANNER_SYSTEM_PROMPT
        user_content = get_tool_planner_user_prompt(user_message, intent)

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0,
                max_tokens=800,
            )

            content = response.choices[0].message.content
            data = self._parse_json(content)

            tool_calls = []
            for tc in data.get("tool_calls", []):
                tool_calls.append(ToolCall(
                    tool_name=tc.get("tool_name", ""),
                    arguments=tc.get("arguments", {}),
                    purpose=tc.get("purpose", ""),
                ))

            return ToolPlan(
                tool_calls=tool_calls[:3],  # Max 3 tools
                reasoning=data.get("reasoning", ""),
            )

        except Exception as e:
            # Default fallback plan
            return ToolPlan(
                tool_calls=[],
                reasoning=f"Error creating plan: {str(e)}",
            )

    # =========================================================================
    # Tool Execution Layer
    # =========================================================================

    def _execute_tools(self, plan: ToolPlan) -> dict[str, Any]:
        """Execute tools and return results."""
        results = {}

        for i, tool_call in enumerate(plan.tool_calls):
            tool_name = tool_call.tool_name
            args = tool_call.arguments

            try:
                if tool_name == "search_transactions":
                    result = self.tools.search_transactions(**args)
                elif tool_name == "get_transaction_stats":
                    result = self.tools.get_transaction_stats(**args)
                elif tool_name == "get_spending_trends":
                    result = self.tools.get_spending_trends(**args)
                elif tool_name == "get_category_list":
                    result = self.tools.get_category_list()
                elif tool_name == "get_account_list":
                    result = self.tools.get_account_list()
                elif tool_name == "get_recurring_transactions":
                    result = self.tools.get_recurring_transactions(**args)
                else:
                    result = f"Unknown tool: {tool_name}"

                results[f"tool_{i}_{tool_name}"] = {
                    "tool_name": tool_name,
                    "arguments": args,
                    "purpose": tool_call.purpose,
                    "result": result,
                }
            except Exception as e:
                results[f"tool_{i}_{tool_name}"] = {
                    "tool_name": tool_name,
                    "arguments": args,
                    "purpose": tool_call.purpose,
                    "error": str(e),
                }

        return results

    def _execute_single_tool(self, tool_call: ToolCall) -> dict[str, Any]:
        """Execute a single tool and return result."""
        tool_name = tool_call.tool_name
        args = tool_call.arguments

        try:
            if tool_name == "search_transactions":
                result = self.tools.search_transactions(**args)
            elif tool_name == "get_transaction_stats":
                result = self.tools.get_transaction_stats(**args)
            elif tool_name == "get_spending_trends":
                result = self.tools.get_spending_trends(**args)
            elif tool_name == "get_category_list":
                result = self.tools.get_category_list()
            elif tool_name == "get_account_list":
                result = self.tools.get_account_list()
            elif tool_name == "get_recurring_transactions":
                result = self.tools.get_recurring_transactions(**args)
            else:
                result = f"Unknown tool: {tool_name}"

            return {
                "tool_name": tool_name,
                "arguments": args,
                "purpose": tool_call.purpose,
                "result": result,
            }
        except Exception as e:
            return {
                "tool_name": tool_name,
                "arguments": args,
                "purpose": tool_call.purpose,
                "error": str(e),
            }

    # =========================================================================
    # LLM #3: Observation Gate
    # =========================================================================

    def _observe_results(
        self,
        user_message: str,
        intent: IntentResult,
        tool_results: dict[str, Any],
        client: openai.Client,
        model: str,
    ) -> ObservationResult:
        """
        Evaluate tool results and decide next step.
        Temperature: 0 (deterministic)

        Returns ObservationResult with decision:
        - PROCEED: Results sufficient, go to synthesis
        - FOLLOW_UP: Need one additional tool based on results
        - CLARIFY: Ask user for clarification
        """
        # Skip observation gate for empty tool results or special modes
        if not tool_results:
            return ObservationResult(
                decision=ObservationDecision.PROCEED,
                reasoning="No tool results to evaluate",
            )

        system_prompt = OBSERVATION_GATE_SYSTEM_PROMPT
        user_content = get_observation_gate_user_prompt(
            user_message, tool_results, intent.mode.value
        )

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0,
                max_tokens=500,
            )

            content = response.choices[0].message.content
            data = self._parse_json(content)

            decision_str = data.get("decision", "proceed").lower()
            decision = ObservationDecision(decision_str)

            # Parse follow-up tool if present
            follow_up_tool = None
            if decision == ObservationDecision.FOLLOW_UP and data.get("follow_up_tool"):
                ft = data["follow_up_tool"]
                follow_up_tool = ToolCall(
                    tool_name=ft.get("tool_name", ""),
                    arguments=ft.get("arguments", {}),
                    purpose=ft.get("purpose", "Follow-up based on initial results"),
                )

            return ObservationResult(
                decision=decision,
                reasoning=data.get("reasoning", ""),
                follow_up_tool=follow_up_tool,
                clarification_question=data.get("clarification_question"),
            )

        except Exception as e:
            # Default to PROCEED on error (conservative approach)
            return ObservationResult(
                decision=ObservationDecision.PROCEED,
                reasoning=f"Observation error, proceeding: {str(e)}",
            )

    # =========================================================================
    # LLM #4: Advisor Synthesizer
    # =========================================================================

    def _synthesize_response(
        self,
        user_message: str,
        intent: IntentResult,
        tool_results: dict[str, Any],
        client: openai.Client,
        synthesis_model: str,
        user_id: str = "default",
    ) -> str:
        """
        Generate user-facing response from tool results.
        Temperature: 0.3 (slightly creative for natural language)
        """
        # Handle special modes
        if intent.mode == AgentMode.CLARIFICATION:
            return intent.clarification_needed or "Could you please provide more details about what you'd like to know?"

        if intent.mode == AgentMode.OUT_OF_SCOPE:
            return self._get_out_of_scope_response(intent.out_of_scope_reason)

        # Get synthesis prompt with user profile context
        system_prompt = self._get_synthesis_prompt(user_id)

        # Build tool results context
        tool_context = "Tool Results:\n"
        for key, value in tool_results.items():
            tool_context += f"\n{key}:\n{json.dumps(value, indent=2)}\n"

        user_content = f"""User query: {user_message}

{tool_context}

Generate a helpful response based on the tool results above. Remember to only use numbers that appear in the results."""

        try:
            # Use synthesis_model for user-facing responses (may be higher quality model)
            response = client.chat.completions.create(
                model=synthesis_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,
                max_tokens=1500,
            )

            return response.choices[0].message.content or "I couldn't generate a response."

        except Exception as e:
            return f"I encountered an error while preparing your response: {str(e)}"

    def _get_synthesis_prompt(self, user_id: str) -> str:
        """Get synthesis prompt with user profile context."""
        profile = self.profile_repo.get(user_id)
        currency = profile.currency if profile else "USD"
        display_name = profile.display_name if profile else None
        return get_synthesis_prompt(currency, display_name)

    def _get_out_of_scope_response(self, reason: str | None) -> str:
        """Generate appropriate response for out-of-scope requests."""
        return get_out_of_scope_response(reason)

    # =========================================================================
    # Response Validator
    # =========================================================================

    def _validate_response(self, response: str, tool_results: dict[str, Any]) -> ValidationResult:
        """
        Validate response for numerical integrity and compliance.
        """
        # Extract numbers from response
        response_numbers = set(re.findall(r'\$?[\d,]+\.?\d*', response))

        # Extract numbers from tool results
        results_str = json.dumps(tool_results)
        results_numbers = set(re.findall(r'\$?[\d,]+\.?\d*', results_str))

        # Check for unauthorized numbers (allow common numbers like years, small counts)
        unauthorized = set()
        for num in response_numbers:
            clean_num = num.replace('$', '').replace(',', '')
            try:
                val = float(clean_num)
                # Allow small integers (counts, years, etc.)
                if val > 100 and num not in results_numbers and clean_num not in results_str:
                    unauthorized.add(num)
            except ValueError:
                pass

        # Check for prohibited phrases
        found_phrases = []
        response_lower = response.lower()
        for phrase in PROHIBITED_PHRASES:
            if phrase in response_lower:
                found_phrases.append(phrase)

        if unauthorized or found_phrases:
            return ValidationResult(
                valid=False,
                reason="Response contains unauthorized numbers or prohibited phrases",
                unauthorized_numbers=unauthorized,
                prohibited_phrases=found_phrases,
            )

        return ValidationResult(valid=True)

    # =========================================================================
    # Helper Methods
    # =========================================================================

    def _parse_json(self, content: str) -> dict:
        """Extract and parse JSON from LLM response."""
        # Try to find JSON in the content
        json_start = content.find('{')
        json_end = content.rfind('}') + 1

        if json_start >= 0 and json_end > json_start:
            json_str = content[json_start:json_end]
            return json.loads(json_str)

        return {}

    # =========================================================================
    # Main Chat Method
    # =========================================================================

    async def chat(
        self, user_message: str, user_id: str = "default", include_metadata: bool = False
    ) -> str | AgentResponse:
        """
        Process a user message using observation gate architecture.

        Flow:
        1. Get/create session, check rate limit
        2. Get AI client from user's profile settings
        3. Clear expired cache
        4. Classify intent (LLM #1: temp=0)
        5. Plan tool calls (LLM #2: temp=0)
        6. Execute tools
        7. Observation gate: evaluate results (LLM #3: temp=0)
        8. If FOLLOW_UP: execute follow-up tool
        9. If CLARIFY: return clarification question
        10. Synthesize response (LLM #4: temp=0.3, synthesis_model)
        11. Validate response
        12. Update session and log audit

        Args:
            user_message: The user's message
            user_id: User identifier
            include_metadata: If True, return AgentResponse with metadata

        Returns:
            str or AgentResponse depending on include_metadata
        """
        import time
        start_time = time.time()

        session = self._get_or_create_session(user_id)
        observation_decision = ObservationDecision.PROCEED
        follow_up_used = False
        tool_call_metadata: list[ToolCallMetadata] = []

        try:
            # Step 1: Check rate limit
            if not self._check_rate_limit(session):
                rate_limit_msg = (
                    "I've received many queries recently. Let me work with what we have, "
                    "or we can continue in a moment."
                )
                self._log_audit(
                    session.session_id, user_id, user_message, error="rate_limit_exceeded"
                )
                if include_metadata:
                    return AgentResponse(response=rate_limit_msg, metadata=None)
                return rate_limit_msg

            # Record this request
            self._record_request(session)

            # Step 2: Get AI client from user's profile
            client, model, synthesis_model = self._get_ai_client(user_id)

            # Step 3: Clear expired cache
            self._clear_expired_cache(session)

            # Add user message to history
            session.messages.append(ConversationMessage(
                role="user",
                content=user_message,
            ))

            # Step 4: Classify intent (LLM #1)
            intent = self._classify_intent(user_message, session, client, model)

            # Step 5: Plan tools (LLM #2)
            plan = self._plan_tools(intent, user_message, client, model)

            # Step 6: Execute tools
            tool_results = {}
            if plan.tool_calls:
                tool_start = time.time()
                tool_results = self._execute_tools(plan)
                tool_duration = int((time.time() - tool_start) * 1000)

                # Track tool metadata
                for tc in plan.tool_calls:
                    key = f"tool_{plan.tool_calls.index(tc)}_{tc.tool_name}"
                    status = "success" if key in tool_results and "error" not in tool_results.get(key, {}) else "error"
                    tool_call_metadata.append(ToolCallMetadata(
                        name=tc.tool_name,
                        status=status,
                        duration_ms=tool_duration // len(plan.tool_calls),
                    ))

                # Cache results
                session.tool_results_cache = tool_results
                session.cache_timestamp = datetime.utcnow()

            # Step 7: Observation Gate (LLM #3)
            # Only run if explicitly flagged as needing follow-up (conservative approach)
            if tool_results and intent.may_need_followup:
                observation = self._observe_results(user_message, intent, tool_results, client, model)
                observation_decision = observation.decision

                # Step 8: Handle FOLLOW_UP - execute one additional tool
                if observation.decision == ObservationDecision.FOLLOW_UP and observation.follow_up_tool:
                    follow_up_result = self._execute_single_tool(observation.follow_up_tool)
                    tool_results[f"followup_{observation.follow_up_tool.tool_name}"] = follow_up_result
                    follow_up_used = True

                    # Track follow-up tool metadata
                    status = "success" if "error" not in follow_up_result else "error"
                    tool_call_metadata.append(ToolCallMetadata(
                        name=observation.follow_up_tool.tool_name,
                        status=status,
                        duration_ms=None,
                    ))

                    # Update cache
                    session.tool_results_cache = tool_results
                    session.cache_timestamp = datetime.utcnow()

                # Step 9: Handle CLARIFY - return clarification question
                elif observation.decision == ObservationDecision.CLARIFY and observation.clarification_question:
                    response = observation.clarification_question

                    # Update session
                    session.messages.append(ConversationMessage(
                        role="assistant",
                        content=response,
                        tool_results=tool_results,
                    ))

                    # Log audit
                    self._log_audit(
                        session.session_id, user_id, user_message, intent=intent,
                        tool_calls=[{"tool_name": tc.tool_name} for tc in plan.tool_calls],
                        response=response
                    )

                    if include_metadata:
                        latency_ms = int((time.time() - start_time) * 1000)
                        metadata = ResponseMetadata(
                            intent=intent.mode.value,
                            confidence=intent.confidence,
                            tools_called=tool_call_metadata,
                            observation_decision=observation_decision.value,
                            latency_ms=latency_ms,
                            follow_up_used=follow_up_used,
                        )
                        return AgentResponse(response=response, metadata=metadata)
                    return response

            # Step 10: Synthesize response (LLM #4 with synthesis_model)
            response = self._synthesize_response(user_message, intent, tool_results, client, synthesis_model, user_id)

            # Step 11: Validate response
            validation = self._validate_response(response, tool_results)
            if not validation.valid:
                # Log validation failure but still return response
                self._log_audit(
                    session.session_id, user_id, user_message, intent=intent,
                    tool_calls=[{"tool_name": tc.tool_name} for tc in plan.tool_calls],
                    response=response,
                    error=f"validation_failed: {validation.reason}"
                )

            # Step 12: Update session
            session.messages.append(ConversationMessage(
                role="assistant",
                content=response,
                tool_results=tool_results,
            ))

            # Keep only last 10 message pairs
            if len(session.messages) > 20:
                session.messages = session.messages[-20:]

            # Log successful interaction
            self._log_audit(
                session.session_id, user_id, user_message, intent=intent,
                tool_calls=[{"tool_name": tc.tool_name} for tc in plan.tool_calls],
                response=response
            )

            if include_metadata:
                latency_ms = int((time.time() - start_time) * 1000)
                metadata = ResponseMetadata(
                    intent=intent.mode.value,
                    confidence=intent.confidence,
                    tools_called=tool_call_metadata,
                    observation_decision=observation_decision.value,
                    latency_ms=latency_ms,
                    follow_up_used=follow_up_used,
                )
                return AgentResponse(response=response, metadata=metadata)

            return response

        except Exception as e:
            error_msg = f"I encountered an error while processing your request: {str(e)}"

            # Log error
            self._log_audit(
                session.session_id, user_id, user_message, error=str(e)
            )

            if include_metadata:
                return AgentResponse(response=error_msg, metadata=None)
            return error_msg

    async def chat_stream(
        self, user_message: str, user_id: str = "default"
    ) -> AsyncIterator[str]:
        """
        Process a user message and stream the response.

        Yields chunks of the response as they are generated.
        Uses the synthesis_model with streaming enabled.
        """
        session = self._get_or_create_session(user_id)

        try:
            # Check rate limit
            if not self._check_rate_limit(session):
                yield (
                    "I've received many queries recently. Let me work with what we have, "
                    "or we can continue in a moment."
                )
                return

            # Record this request
            self._record_request(session)

            # Get AI client from user's profile
            client, model, synthesis_model = self._get_ai_client(user_id)

            # Clear expired cache
            self._clear_expired_cache(session)

            # Add user message to history
            session.messages.append(ConversationMessage(
                role="user",
                content=user_message,
            ))

            # Classify intent (LLM #1)
            intent = self._classify_intent(user_message, session, client, model)

            # Handle special modes without streaming
            if intent.mode == AgentMode.CLARIFICATION:
                response = intent.clarification_needed or "Could you please provide more details?"
                yield response
                session.messages.append(ConversationMessage(role="assistant", content=response))
                return

            if intent.mode == AgentMode.OUT_OF_SCOPE:
                response = self._get_out_of_scope_response(intent.out_of_scope_reason)
                yield response
                session.messages.append(ConversationMessage(role="assistant", content=response))
                return

            # Plan tools (LLM #2)
            plan = self._plan_tools(intent, user_message, client, model)

            # Execute tools
            tool_results = {}
            if plan.tool_calls:
                tool_results = self._execute_tools(plan)
                session.tool_results_cache = tool_results
                session.cache_timestamp = datetime.utcnow()

            # Observation Gate (LLM #3)
            # Only run if explicitly flagged as needing follow-up (conservative approach)
            if tool_results and intent.may_need_followup:
                observation = self._observe_results(user_message, intent, tool_results, client, model)

                # Handle FOLLOW_UP - execute one additional tool
                if observation.decision == ObservationDecision.FOLLOW_UP and observation.follow_up_tool:
                    follow_up_result = self._execute_single_tool(observation.follow_up_tool)
                    tool_results[f"followup_{observation.follow_up_tool.tool_name}"] = follow_up_result
                    session.tool_results_cache = tool_results
                    session.cache_timestamp = datetime.utcnow()

                # Handle CLARIFY - return clarification question (not streamed)
                elif observation.decision == ObservationDecision.CLARIFY and observation.clarification_question:
                    response = observation.clarification_question
                    yield response
                    session.messages.append(ConversationMessage(
                        role="assistant",
                        content=response,
                        tool_results=tool_results,
                    ))
                    self._log_audit(
                        session.session_id, user_id, user_message, intent=intent,
                        tool_calls=[{"tool_name": tc.tool_name} for tc in plan.tool_calls],
                        response=response
                    )
                    return

            # Build synthesis prompt with user context
            system_prompt = self._get_synthesis_prompt(user_id)

            tool_context = "Tool Results:\n"
            for key, value in tool_results.items():
                tool_context += f"\n{key}:\n{json.dumps(value, indent=2)}\n"

            user_content = f"""User query: {user_message}

{tool_context}

Generate a helpful response based on the tool results above. Remember to only use numbers that appear in the results."""

            # Stream the response (LLM #4 with synthesis_model)
            full_response = ""
            try:
                stream = client.chat.completions.create(
                    model=synthesis_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content},
                    ],
                    temperature=0.3,
                    max_tokens=1500,
                    stream=True,
                )

                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        full_response += content
                        yield content

            except Exception as e:
                error_msg = f"I encountered an error while preparing your response: {str(e)}"
                yield error_msg
                full_response = error_msg

            # Update session
            session.messages.append(ConversationMessage(
                role="assistant",
                content=full_response,
                tool_results=tool_results,
            ))

            # Keep only last 10 message pairs
            if len(session.messages) > 20:
                session.messages = session.messages[-20:]

            # Log audit
            self._log_audit(
                session.session_id, user_id, user_message, intent=intent,
                tool_calls=[{"tool_name": tc.tool_name} for tc in plan.tool_calls],
                response=full_response
            )

        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}"
            yield error_msg
            self._log_audit(session.session_id, user_id, user_message, error=str(e))

    def clear_session(self, user_id: str) -> None:
        """Clear session state for a user."""
        if user_id in self.sessions:
            del self.sessions[user_id]

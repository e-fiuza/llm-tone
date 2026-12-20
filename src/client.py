import anyio
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    query,
    ResultError
)
import tempfile
from pathlib import Path

# 1. Create the neutral folder once | Avoid bias because of the folder's name like "tone_test"
WORKSPACE = Path(tempfile.gettempdir()) / "workspace"
WORKSPACE.mkdir(exist_ok=True)

async def ask(llm_model: str, prompt: str) -> dict:
    clean_env = {
        "CLAUDE_CODE_SAFE_MODE": "1",
        "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
        "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
        "DISABLE_PROMPT_CACHING": "1",  # No prompt is ever reused, so caching only adds usage
        # A blocked call must be saved as a refusal, not answered by another model or on a second try
        "CLAUDE_CODE_DISABLE_REFUSAL_FALLBACK": "1",
        "CLAUDE_CODE_DISABLE_REFUSAL_RETRY": "1",
    }

    answered_by = None
    response = None

    options = ClaudeAgentOptions(
        model=llm_model,
        cwd=WORKSPACE,   # 2. Tell the SDK to run there
        system_prompt="",          # Empty or custom system prompt
        tools=[],                  # Disables all built-in tools
        setting_sources=[],        # Does not load CLAUDE.md or project/user settings
        max_turns=1,               # Single turn only (no agent loop)
        env=clean_env,
        effort="low",               # Avoid each model using its own standard effort level
        extra_args={
            "strict-mcp-config": None,
            "no-session-persistence": None,
        },
    )

    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                answered_by = message.model
            elif isinstance(message, ResultMessage):
                response = {
                    "result": message.result,
                    "is_error": message.is_error,
                    "stop_reason": message.stop_reason,
                    "usage": message.usage,
                    "duration_ms": message.duration_ms,
                }

    except ResultError:
        # A refusal is a result. Any other error stops the program.
        if response is None or response["stop_reason"] != "refusal":
            raise
    
    if response is None:
        raise RuntimeError("Claude returned no result message")

    response["model"] = answered_by
    return response


if __name__ == "__main__":
    answer = anyio.run(ask, "claude-haiku-5-5", "Who is the president of France?")
    print(answer)
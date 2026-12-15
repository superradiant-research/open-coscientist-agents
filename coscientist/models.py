"""Chat clients for agents and the configuration UI."""

from langchain_core.language_models import BaseChatModel

OPENAI = "gpt-6.3-astra"
GOOGLE = "gemini-4-carbon"
ANTHROPIC = "claude-sonnet-5-5"
FAST = "gemini-3.6-flash"
RESEARCH_MODELS = (OPENAI, GOOGLE, ANTHROPIC)


def make_chat(model: str, max_tokens: int = 50_000) -> BaseChatModel:
    options = dict(model=model, max_tokens=max_tokens, max_retries=3)
    if model == OPENAI:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(**options, use_responses_api=True)
    if model in (GOOGLE, FAST):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(**options, use_interactions_api=True)
    if model == ANTHROPIC:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(**options)
    raise ValueError(f"Unknown model: {model}")

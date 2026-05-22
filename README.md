# 🧠 LangGraph ReAct Agent with Claude "Think" Tool

[![CI](https://github.com/emanueleielo/langgraph-think-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/emanueleielo/langgraph-think-tool/actions/workflows/ci.yml)

Based on the [langchain-ai/react-agent](https://github.com/langchain-ai/react-agent) template.

This template showcases a [ReAct agent](https://arxiv.org/abs/2210.03629) implemented using [LangGraph](https://github.com/langchain-ai/langgraph), extended with a **Claude-style "think" tool** that enables structured internal reasoning before taking any action—ideal for complex multi-step workflows and policy-compliant environments.

> Inspired by Anthropic’s "think" tool for Claude 3.7 and τ-Bench benchmark: [Read the blog post](https://www.anthropic.com/news/the-think-tool)

---

## 🚀 Features

- 🧠 **`think` Tool**: A no-op scratchpad tool; the system prompt instructs the agent to call it before acting, so each reasoning step shows up as a tool call in the message history and in LangGraph Studio / LangSmith traces.
- 🔁 **ReAct Agent Loop**: Reason → Act → Observe → Repeat.
- 🔌 **Pluggable Tooling**: Easily integrate new tools (e.g., search, APIs).
- 🧩 **LangGraph Studio Ready**: Visualize and edit the graph in-browser.

---

## 🔍 What’s New

This fork adds a Claude-inspired `think` tool with the following logic:

```python
def think(thought: str) -> str:
    """Use the tool to think about something. (...)"""
    return thought
```

Used as a scratchpad to:
- List applicable rules
- Check required information
- Validate planned actions
- Reflect on tool outputs

📌 The instruction to use the tool lives in `SYSTEM_PROMPT` (`src/agent/prompts.py`) and can be overridden per run through the `system_prompt` field of `Configuration`. The only placeholder substituted is `{system_time}`.

---

## 📈 Use Cases

- Complex workflows (e.g., booking, support, compliance)
- Long tool-call chains needing internal verification
- Reasoning transparency and debuggability
- Agents operating in policy-heavy domains (e.g., airline, finance, legal)

---

## 🛠️ Getting Started

Requires Python 3.11+.

1. Clone the repo
2. Create a `.env` file from `.env.example` (it is git-ignored)
3. Install the project and the LangGraph CLI: `pip install -r requirements.txt`
4. Add your API keys: `TAVILY_API_KEY` for search, plus the key for the model
   provider you use (`OPENAI_API_KEY` for the default `openai/gpt-4o-mini`, or
   `ANTHROPIC_API_KEY` if you set `model` to e.g. `anthropic/claude-sonnet-4-5`)
5. Start the dev server and open LangGraph Studio: `langgraph dev`

Run the offline unit tests with `make test`.

---


## 🧩 File Overview

| File                          | Purpose                                  |
|------------------------------|------------------------------------------|
| `src/agent/tools.py`         | Includes `think` and `search` (Tavily, via `langchain-tavily`) tools |
| `src/agent/prompts.py`       | System and think prompt configuration    |
| `src/agent/configuration.py` | Central configuration (e.g. model setup) |

---

## 📚 Resources

- [Anthropic "Think" Tool Post](https://www.anthropic.com/news/the-think-tool)
- [LangGraph Documentation](https://github.com/langchain-ai/langgraph)
- [LangChain Tools Guide](https://python.langchain.com/docs/concepts/#tools)

---

## 🧰 Tools Configuration

You can modify the tool list in `src/agent/tools.py`:

```python
TOOLS: List[Callable[..., Any]] = [search, think]
```

And the system prompt logic in `src/agent/prompts.py`.

---

## ✅ Development Tips

- Use hot reload in LangGraph Studio
- Add custom nodes for internal logging or external validation
- Extend `think()` to support domain-specific policies or memory

"""This module provides example tools for web scraping and search functionality.

It includes a basic Tavily search function (as an example)

These tools are intended as free examples to get started. For production use,
consider implementing more robust and specialized tools tailored to your needs.
"""
from typing import Any, Callable, List, Optional, cast

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import InjectedToolArg
from langchain_tavily import TavilySearch
from typing_extensions import Annotated

from src.agent.configuration import Configuration


async def search(
    query: str, *, config: Annotated[RunnableConfig, InjectedToolArg]
) -> Optional[dict[str, Any]]:
    """Search for general web results.

    This function performs a search using the Tavily search engine, which is designed
    to provide comprehensive, accurate, and trusted results. It's particularly useful
    for answering questions about current events.
    """
    configuration = Configuration.from_runnable_config(config)
    wrapped = TavilySearch(max_results=configuration.max_search_results)
    return cast(dict[str, Any], await wrapped.ainvoke({"query": query}))


def think(thought: str) -> str:
    """Use the tool to think about something.

    It will not obtain new information or take any actions; it only records the
    thought so you can reason step by step. Use it as the first step of your
    workflow and whenever complex reasoning, checking rules or planning the next
    tool call is needed.

    Args:
        thought: A thought to think about.
    """
    return thought


TOOLS: List[Callable[..., Any]] = [search,think]

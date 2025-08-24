from utility.wiki import get_wikipedia_summary
from pydantic import PrivateAttr
from langchain.tools import BaseTool

class MyWikipediaAPIWrapper:
    def __init__(self, max_chars=500):
        self.max_chars = max_chars

    def run(self, query):
        return get_wikipedia_summary(query, max_chars=self.max_chars)
    


class MyWikipediaTool(BaseTool):
    name: str = "CustomWikipediaSearch"
    description: str = "Search Wikipedia for a summary of a topic."

    # ✅ Define the private attribute properly
    _wrapper: MyWikipediaAPIWrapper = PrivateAttr()

    def __init__(self, wrapper: MyWikipediaAPIWrapper):
        # Must call super first!
        super().__init__()
        self._wrapper = wrapper

    def _run(self, query: str) -> str:
        return self._wrapper.run(query)

    def _arun(self, query: str):
        raise NotImplementedError("Async not supported.")

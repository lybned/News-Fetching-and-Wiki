from utility.news import get_all_news
from pydantic import PrivateAttr
from langchain.tools import BaseTool

class NewsAPIWrapper:
    def __init__(self, max_chars=500):
        self.max_chars = max_chars

    def run(self, query):
        return get_all_news(query, max_chars=self.max_chars)
    
class NewsTool(BaseTool):
    name: str = "CustomNewsSearch"
    description: str = "Search CNN and Fox News for headlines of a topic."

    # ✅ Define the private attribute properly
    _wrapper: NewsAPIWrapper = PrivateAttr()

    def __init__(self, wrapper: NewsAPIWrapper):
        # Must call super first!
        super().__init__()
        self._wrapper = wrapper

    def _run(self, query: str) -> str:
        return self._wrapper.run(query)

    def _arun(self, query: str):
        raise NotImplementedError("Async not supported.")
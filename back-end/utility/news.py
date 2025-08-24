import requests
from datetime import date
import os

# General news tool
def get_all_news(query, max_chars=500):
    cnn_result = get_news_summary(query,"cnn", "CNN", max_chars)
    fox_result = get_news_summary(query, "fox-news", "Fox News", max_chars)
    abc_result = get_news_summary(query, "abc-news", "ABC News", max_chars)
    return cnn_result + fox_result + abc_result

def get_news_summary(query, source, news_source, max_chars=500):
    today = date.today().isoformat()  # e.g., '2025-07-26'
    #print(today)
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "sources": source,
        "sortBy": "relevancy,publishedAt",
        #"searchIn": "title,description",
        "pageSize": 2,
        "apiKey":  os.getenv("NEWS_API_KEY")
    }
    response = requests.get(url, params=params)
    data = response.json()
    dictionary = [ {"title": a['title'], "url":a['url'] , "description": a['description'], "source": news_source, "content": a["content"]} for a in data["articles"]]
    #headlines = [f"- {a['title']}\nSource: {a['url']}\nContent: {a['description']}\n" for a in data["articles"]]
    #new_links = [a['title'] for a in data["articles"]]
    #return ["\n\n".join(headlines), new_links]
    return dictionary
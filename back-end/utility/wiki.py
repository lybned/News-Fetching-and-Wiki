import requests
from datetime import date
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

def get_wikipedia_summary(query, max_chars=500):
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": 1,
        "format": "json"
    }

    response = requests.get(url, params=params)
    data = response.json()
    #print(data)
    search_results = data.get("query", {}).get("search", [])
    if not search_results:
        return "No article found for your query."

    title = search_results[0]["title"]

    # Step 2: Fetch the article summary using the title
    extract_params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "exintro": True,
        "explaintext": True,
        "titles": title
    }

    extract_response = requests.get(url, params=extract_params)
    extract_data = extract_response.json()
    page = next(iter(extract_data["query"]["pages"].values()))

    summary = page.get("extract", "No summary found.")

    llm = ChatGroq(model="llama-3.1-8b-instant")  # or llama-3.1-8b-instant

    prompt = PromptTemplate.from_template("Please summarize the following text in a few sentences:\n\n{text}")
    summarize_chain = prompt | llm | StrOutputParser()

    summ = summarize_chain.invoke({"text": summary})

    return summ

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from Tools.NewsTool import NewsTool, NewsAPIWrapper
from Tools.WikiTool import MyWikipediaTool, MyWikipediaAPIWrapper
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage
from typing import Annotated
from langgraph.graph.message import add_messages
from IPython.display import Image, display              # 
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode                 # 
from langgraph.prebuilt import tools_condition          # When should we call the tool node.
from langchain_core.messages import HumanMessage
import requests
from flask import Flask, request, render_template, jsonify
from flask_cors import CORS
import json
from utility.rag import build_rag, retrieve_context, answer_question

load_dotenv()

os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_KEY")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_KEY")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
llm_helper = ChatGroq(model="llama-3.1-8b-instant")
generator = ChatGroq(model="llama-3.1-8b-instant")




class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def tool_calling_llm(state:State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


wrapper = NewsAPIWrapper(max_chars=500)
news_tool = NewsTool(wrapper=wrapper)

wrapper = MyWikipediaAPIWrapper(max_chars=500)
wiki_tool = MyWikipediaTool(wrapper=wrapper)

Tools = [wiki_tool, news_tool ]
llm = ChatGroq(model="llama-3.1-8b-instant")
llm_with_tools = llm.bind_tools(tools=Tools)

# All nodes
builder = StateGraph(State)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode(Tools))

# If the latest message result from assistant is a tool call, then we use the tools
# Otherwise we jump to the END
builder.add_conditional_edges("tool_calling_llm", tools_condition)

# From the start to tool calling llm
builder.add_edge(START, "tool_calling_llm")

builder.add_edge("tools", END)

graph = builder.compile()

# Display the existing graph
display(Image(graph.get_graph().draw_mermaid_png()))


app = Flask(__name__)

# Allow only React dev server origin
CORS(app, origins=["http://localhost:5173"])

# This function handles user input and returns a response
def process_user_input(user_input):
    result = graph.invoke({"messages": HumanMessage(content=user_input)})
    #for m in result['messages']:
        #m.pretty_print()

    text = result["messages"][-1].content
    #print(text)
    try:
        text_list = json.loads(text)
    except:
        print("WRONG")
        print(text)
        return text
    return text_list

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['GET','POST'])
def process():
    if request.method == "POST":
        data = request.get_json()
        user_input = data.get("data", "")
        print(user_input)        
        response_text = process_user_input(user_input)
        
        return jsonify({'response': response_text})

    return render_template("index.html", response=None, title_list=[])


@app.route('/setup_llm', methods=['GET','POST'])
def setup_llm():
    if request.method == "POST":
        data = request.get_json()
        user_input = data.get("data", "")
        build_rag(user_input)

        return jsonify({'response': ""})

    return render_template("index.html", response=None, title_list=[])



@app.route('/ask_news', methods=['GET','POST'])
def ask_news():
    if request.method == "POST":
        data = request.get_json()
        user_input = data.get("data", "")
        llm_response = answer_question(user_input, k=6)
        print(llm_response)
        return jsonify({'response': llm_response})

    return render_template("index.html", response=None, title_list=[])

@app.route("/api/run", methods=["GET","POST"])
def run_api():
    if request.method == "POST":
        title = request.form.get("input")
        # Do something with the title...
        return render_template("index.html", 
                                chat_data = title)
    return render_template("index.html")
if __name__ == '__main__':
    app.run(debug=False, use_reloader=False)

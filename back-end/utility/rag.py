
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
### ---- The LLM Answering Question Part ----- ###

def build_rag(raw_text: str):
    """Reset the RAG index with new content."""
    global vectorstore, generator

    # 1. Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )
    docs = splitter.create_documents([raw_text])

    # 2. Embeddings
    embedder = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    # 3. Vector store (FAISS in-memory)
    vectorstore = FAISS.from_documents(docs, embedder)

    # 4. LLM generator (HuggingFace pipeline)
    #generator = #pipeline("text2text-generation", model=GEN_MODEL)

    return vectorstore


def retrieve_context(query: str, k: int = 4):
    """Return top-k relevant chunks for a query."""
    global vectorstore
    if vectorstore is None:
        return ["RAG not initialized. Call build_rag(news_text) first."]

    docs = vectorstore.similarity_search(query, k=k)
    return [doc.page_content for doc in docs]


def answer_question(query: str, k: int = 4):
    """Retrieve context and use LLM to generate an answer."""
    global generator
    if vectorstore is None or generator is None:
        return "RAG not initialized. Please call build_rag(news_text) first."

    # 1. Retrieve context
    contexts = retrieve_context(query, k=k)
    context_text = "\n\n".join(contexts)

    # 2. Build prompt
    prompt = f"""Answer the question provided only based on the news in the context.\n
    If the answer is not in the context, say you don't know.

    Context:
    {context_text}

    Question: {query}
    """
    print(prompt)
    # 3. Generate
    output = generator.invoke(prompt)#generator(prompt, do_sample=False)[0]["generated_text"]
    return output.content
    #return output.strip()
### ---- THE END OF LLM Answering Question Part ----- ###
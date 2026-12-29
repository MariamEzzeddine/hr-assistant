import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

load_dotenv()

# 1. Split the handbook into one chunk per section
splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "document"), ("##", "topic")],
    strip_headers=False,
)
chunks = splitter.split_text(Path("handbook.md").read_text(encoding="utf-8"))

# 2. Turn each chunk into a vector and store it
embeddings = GoogleGenerativeAIEmbeddings(model=os.environ["EMBEDDING_MODEL"])
vector_store = InMemoryVectorStore(embeddings)
vector_store.add_documents(chunks)


# 3. Find the chunks closest in meaning to a question
def search_policies(question: str, k: int = 3):
    return vector_store.similarity_search_with_score(question, k=k)
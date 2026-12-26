"""Step 8: the same pipeline with LangChain (LCEL). Compare it line by line with rag.py.
LCEL = LangChain Expression Language: you join steps with | like a Unix pipe."""
import os
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from rag import make_chunks, SYSTEM

BASE = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
KEY = os.getenv("LLM_API_KEY", "ollama")
llm = ChatOpenAI(base_url=BASE, api_key=KEY, model=os.getenv("LLM_MODEL", "qwen2.5:3b"), temperature=0)
emb = OpenAIEmbeddings(base_url=BASE, api_key=KEY, model=os.getenv("EMBED_MODEL", "nomic-embed-text"),
                       check_embedding_ctx_length=False)   # skip OpenAI's tokenizer; Ollama counts its own tokens

docs = [Document(page_content=c["text"], metadata={"id": c["id"]}) for c in make_chunks("section")]
store = InMemoryVectorStore.from_documents(docs, emb)            # 1. index
retriever = store.as_retriever(search_kwargs={"k": 3})           # 2. retrieve


def format_docs(ds):
    return "\n\n".join(f"[{d.metadata['id']}]\n{d.page_content}" for d in ds)


prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("human", "Context:\n{context}\n\nQuestion: {question}")])
chain = ({"context": retriever | format_docs, "question": RunnablePassthrough()} | prompt | llm | StrOutputParser())   # 3-5

for q in ["How many colour pages can I print each month?", "What is the parental leave policy?"]:
    print("Q:", q)
    print("A:", chain.invoke(q).strip(), "\n")
print("Same five steps as rag.py: index, retrieve, format, prompt, model. LangChain saves wiring;")
print("it doesn't decide chunking, thresholds, citations checks or evals for you. Those are still your job.")

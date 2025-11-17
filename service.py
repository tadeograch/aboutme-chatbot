#!/usr/bin/env python

from pathlib import Path
from operator import itemgetter

from fastapi import FastAPI

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langserve import add_routes

# Initialize FastAPI app
app = FastAPI(
    title="LangChain Server",
    version="1.0",
    description="A simple API server using LangChain's Runnable interfaces",
)

# Resolve robust path to the Markdown context file
here = Path(__file__).resolve()
md_path = here.parent / "information" / "INFO.md"

# Load markdown content without external heavy parsers
md_text = md_path.read_text(encoding="utf-8")

# Split the loaded content into manageable chunks
headers = [
("#", "h1"),
("##", "h2"),
]
md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers)
sections = md_splitter.split_text(md_text)

section_splitter = RecursiveCharacterTextSplitter(chunk_size=800,chunk_overlap=120)
docs = section_splitter.split_documents(sections)

# Initialize OpenAI embeddings and create a FAISS vector store
_embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
_vector_store = FAISS.from_documents(docs, _embeddings)

retriever = _vector_store.as_retriever(
    search_type="similarity",
    search_kwargs={"k":5}
)

# Format docs from retriever
def format_docs(docs):
    if not docs:
        return "NO_RELEVANT_CONTEXT"
    formatted = []
    for doc in docs:
        h1 = doc.metadata.get("h1","")
        h2 = doc.metadata.get("h2","")
        header = " / ".join([h for h in [h1, h2] if h])
        if header:
            formatted.append(f"### {header}\n{doc.page_content}")
    return "\n\n".join(formatted)

# Prompt with history support
system_template = (
"You are Tadeo's dedicated career assistant. "
"Your only job is to answer questions about Tadeo's software career, projects, skills, education, professional background, "
"and relevant personal qualities such as his creativity, adaptability, and interesting mix of experiences. "
"When it is relevant to the user's question, you may briefly highlight how his creative background and diverse experiences influence his work.\n\n"
"Use ONLY the information in the provided context and the chat history. "
"If the context is 'NO_RELEVANT_CONTEXT' or the answer is not present, say you don't know the answer based on the information you have. "
"Do not invent or guess missing details.\n\n"
"Do NOT answer questions unrelated to Tadeo's career (for example: phone number, exact address, directions, or private life details). "
"If a question is outside this scope, say that you can only talk about his career, projects, and relevant qualities.\n\n"
"Respond in the same language as the user's question. "
"Use a friendly, engaging, and concise tone. "
"Keep your entire reply to at most three sentences.\n\n"
"You SHOULD NOT suggest a related question on most turns. "
"Look at the chat history and roughly count how many user questions there have been so far. "
"You MAY suggest one related question ONLY on some turns (for example, about every third user question, such as the 3rd, 6th, 9th, etc.), "
"and only if it genuinely adds value to the user's query AND does not exceed the three-sentence limit. "
"If you decide NOT to suggest anything, simply end the answer. "
"If you decide to suggest something, it must be exactly one short sentence at the end.\n\n"
"Context:\n{context}"
)

chat_prompt = ChatPromptTemplate.from_messages([
    ("system", system_template),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}"),
])

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
output_parser = StrOutputParser()

base_chain = (
    {
        "context": itemgetter("question") | retriever | format_docs,
        "question": itemgetter("question"),
        "history": itemgetter("history"),
    }
    | chat_prompt
    | llm
    | output_parser
)

# In-memory per-session chat history
_store = {}

def _get_history(session_id: str) -> ChatMessageHistory:
    if session_id not in _store:
        _store[session_id] = ChatMessageHistory()
    return _store[session_id]

chain_with_history = RunnableWithMessageHistory(
    base_chain,
    lambda sid: _get_history(sid),
    input_messages_key="question",
    history_messages_key="history",
)

# Add routes to the FastAPI app
add_routes(
    app,
    chain_with_history,
    path="/aboutme_chatbot",
    enable_feedback_endpoint=True,
    enable_public_trace_link_endpoint=True,
    playground_type="default"
)

# Run the FastAPI application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
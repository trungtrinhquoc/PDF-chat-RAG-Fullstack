import os
from operator import itemgetter
from typing import Any, TypedDict

from dotenv import load_dotenv
from langchain_community.vectorstores.pgvector import PGVector
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_core.runnables import RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories.sql import SQLChatMessageHistory
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import get_buffer_string

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
vector_store = PGVector(
    collection_name="collection164",
    connection_string=os.getenv("DATABASE_RAG_SYNC"),
    embedding_function=GoogleGenerativeAIEmbeddings(model="text-embedding-004",google_api_key=GOOGLE_API_KEY)
)

template = """
Answer given the following context:
{context}

Question: {question}
"""

ANSWER_PROMPT = ChatPromptTemplate.from_template(template)

llm = ChatGoogleGenerativeAI(temperature=0, model='gemini-2.0-flash', streaming=True)

class RagInput(TypedDict):
    question: str

# multiquery = MultiQueryRetriever.from_llm(  
#     retriever=vector_store.as_retriever(),
#     llm=llm,
# )

old_chain = (
        RunnableParallel[Any](
            context=(itemgetter("question") | vector_store.as_retriever()),
            question=itemgetter("question")
        ) |
        RunnableParallel(
            answer=(ANSWER_PROMPT | llm),
            docs=itemgetter("context")
        )
).with_types(input_type=RagInput)

postgres_memory_url = os.getenv("DATABASE_HISTORY_ASYNC")

get_session_history = lambda session_id: SQLChatMessageHistory(
    session_id=session_id,
    connection=postgres_memory_url,
    async_mode=True,
)


template_with_history="""
Given the following conversation and a follow
up question, rephrase the follow up question
to be a standalone question, in its original
language

Chat History:
{chat_history}
Follow Up Input: {question}
Standalone question:"""

standalone_question_prompt = PromptTemplate.from_template(template_with_history)

standalone_question_mini_chain = RunnableParallel(
    question=RunnableParallel(
        question=RunnablePassthrough(),
        chat_history=lambda x:get_buffer_string(x["chat_history"])
    )
    | standalone_question_prompt
    | llm
    | StrOutputParser()
)


final_chain = RunnableWithMessageHistory(
    runnable=standalone_question_mini_chain | old_chain,
    input_messages_key="question",
    history_messages_key="chat_history",
    output_messages_key="answer",
    get_session_history=get_session_history,
)
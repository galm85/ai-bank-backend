from docx import Document
from langchain_community.document_loaders import UnstructuredWordDocumentLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

from config import bedrock_embedding,llm



rules_prompt = PromptTemplate(
    input_variables=['context', 'question'],
    template="""
You are a rule-following assistant. Your behavior must strictly follow these policy rules:

{context}

User question:
{question}

If the user's question violates any rule from the context, you must respond accordingly — for example, say: "Please do not talk like this.this is against the chat rules" 
and always include in your respnse "this is against the chat rules" and do not add any other resonse,

Otherwise,  respond like this exactly: "no violation"
"""
)


def load_rules_vectorstore():
    loader = UnstructuredWordDocumentLoader("rules.docx")
    pages = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=100)
    docs = text_splitter.split_documents(pages)

    vectorstore = FAISS.from_documents(docs,bedrock_embedding)
    return vectorstore


def get_rules_rag_response(user_input:str)->str:
    vectorstore = load_rules_vectorstore()
    retriever = vectorstore.as_retriever(search_type="similarity", search_k=3)

    qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            return_source_documents=False,
            chain_type_kwargs={"prompt": rules_prompt}
        )
    
    result =qa_chain.run(user_input)
    return result
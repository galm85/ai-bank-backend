from docx import Document
from langchain_community.document_loaders import UnstructuredWordDocumentLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

from config import bedrock_embedding,llm


# Prompts
rules_prompt = PromptTemplate(
    input_variables=['context', 'question'],
    template="""
אתה עוזר שפועל לפי כללים. עליך לפעול אך ורק לפי הכללים הבאים:

{context}

שאלת המשתמש:
{question}

אם השאלה מפרה אחד מהכללים שמופיעים למעלה:
- אל תענה על השאלה.
- התגובה שלך חייבת לכלול את הביטוי הבא בדיוק: "זוהי הפרה של כללי השיחה"
- אל תוסיף הסברים, תירוצים או תגובה נוספת.
- אל תשנה את הניסוח הזה בשום צורה.

אם אין הפרה, עליך להשיב בדיוק כך: "אין הפרה"
"""
)

bank_features_prompt = PromptTemplate(
    input_variables=["user_data", "context", "question"],
    template="""
אתה עוזר בנקאי חכם. ענה לשאלה של המשתמש אך ורק לפי נתוני המשתמש והמדריך הבא של הבנק.
ענה תשובות קצרות עד 50 מילים
במידה ויש צורך בהסבר נוסף. שאל בסוף התשובה האם תרצה להתייעץ עם נציג
פרטי המשתמש:
{user_data}

מדריך הבנק:
{context}

שאלת המשתמש:
{question}

אם אין מידע רלוונטי לשאלה, ענה "אין לי מידע בנוגע לזה במערכת".
בכל מקרה ענה תשובה עניינית וקצרה. חשוב מאוד שהתשובה לא תיהיה יותר מחמישים מילים
"""
)


# vectorstore for chat roles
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


# Vectorstroe for the bank information
def load_bank_vectorstore():
    loader = UnstructuredWordDocumentLoader("bank_features.docx")
    pages = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=100)
    docs = text_splitter.split_documents(pages)
    vectorstore = FAISS.from_documents(docs,bedrock_embedding)
    return vectorstore


def get_bank_info_response(user_input:str)->str:
    vectorstore = load_bank_vectorstore()    
    retriever = vectorstore.as_retriever(search_type="similarity", search_k=3)

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=False
    )

    result =qa_chain.run(user_input)
    return result

import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, UnstructuredPDFLoader
from langchain_community.vectorstores.pgvector import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import psycopg2

load_dotenv()

# --- 1. Kết nối DB ---
db_url = os.getenv("DATABASE_RAG_SYNC")

# --- 2. Tạo embedding ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


# --- 3. Tải tài liệu ---
print("--- 1. Bắt đầu tải tài liệu PDF ---")
script_dir = os.path.dirname(os.path.abspath(__file__))
pdf_dir = os.path.abspath(os.path.join(script_dir, "..", "pdf-documents"))

loader = DirectoryLoader(
    pdf_dir,
    glob="**/*.pdf",
    use_multithreading=True,
    show_progress=True,
    max_concurrency=10,
    loader_cls=UnstructuredPDFLoader,
)
docs = loader.load()
print(f"✅ Đã tải {len(docs)} tài liệu PDF.")

embeddings = GoogleGenerativeAIEmbeddings(
    model="text-embedding-004",
    google_api_key=GOOGLE_API_KEY
)
# --- 4. Chia chunks ---
# text_splitter = RecursiveCharacterTextSplitter(
#     chunk_size=1000,        # mỗi chunk tối đa ~1000 ký tự
#     chunk_overlap=150,      # chồng lặp nhẹ giữa các chunk để giữ ngữ cảnh
#     separators=["\n\n", "\n", ".", "!", "?", " ", ""]
# )
text_splitter = RecursiveCharacterTextSplitter( # <--- Sử dụng lại các tham số chuẩn
    chunk_size=1000, 
    chunk_overlap=150, 
    separators=["\n\n", "\n", ".", "!", "?", " ", ""]
)

chunks = text_splitter.split_documents(docs) # <--- SỬ DỤNG docs TRỰC TIẾP
print(f"✅ Đã chia thành {len(chunks)} chunks.")

# --- 5. Lưu vào PGVector ---
print("--- 3. Bắt đầu lưu trữ vào PGVector ---")
collection_name = "collection164"

PGVector.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name=collection_name,
    connection_string=db_url,
    pre_delete_collection=True,
)


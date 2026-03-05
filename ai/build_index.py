from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

BASE_DIR = Path(__file__).resolve().parent
RULEBOOK_PATH = BASE_DIR / "rulebook_room1.md"
INDEX_PATH = BASE_DIR / "vector_index"

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

loader = TextLoader(str(RULEBOOK_PATH), encoding="utf-8")
documents = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=50
)
splits = splitter.split_documents(documents)

vectorstore = FAISS.from_documents(splits, embeddings)
vectorstore.save_local(str(INDEX_PATH))

print("✅ FAISS index 생성 완료")

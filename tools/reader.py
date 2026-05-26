from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.config import settings


_splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap,
)


def read_page(url: str) -> str:
    loader = WebBaseLoader(url)
    docs = loader.load()
    chunks = _splitter.split_documents(docs)
    return "\n\n".join(c.page_content for c in chunks[:3])

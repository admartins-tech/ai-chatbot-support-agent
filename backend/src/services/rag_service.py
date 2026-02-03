from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Tuple

from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.schema import SystemMessage

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except Exception:  # pragma: no cover
    from langchain.text_splitter import RecursiveCharacterTextSplitter


log = logging.getLogger(__name__)


class RagService:
    def __init__(
        self,
        documents_dir: Path,
        faiss_dir: Path,
        model_name: str,
        rag_k: int,
        chunk_size: int,
        chunk_overlap: int,
        system_prompt: str,
    ):
        self.documents_dir = documents_dir
        self.faiss_dir = faiss_dir
        self.model_name = model_name
        self.rag_k = rag_k
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.embeddings = OpenAIEmbeddings()
        self.chat = ChatOpenAI(model=self.model_name, temperature=0)

        self.system_message = SystemMessage(content=system_prompt)

        self.vectorstore = self._load_or_build_vectorstore()
        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": self.rag_k})

        self.client_memories: Dict[str, ConversationBufferMemory] = {}

    def _load_documents(self) -> List[Document]:
        if not self.documents_dir.exists():
            raise RuntimeError(f"Documents dir not found: {self.documents_dir}")

        files = sorted(self.documents_dir.glob("*.txt"))
        log.info("RAG documents_dir=%s", self.documents_dir)
        log.info("RAG found %d .txt files: %s", len(files), [f.name for f in files])

        if not files:
            raise RuntimeError(
                f"No .txt documents found in {self.documents_dir}. "
                "Expected files like Manual.txt, Garantia.txt, Autorizadas.txt"
            )

        docs: List[Document] = []
        for fp in files:
            content = fp.read_text(encoding="utf-8").strip()
            if not content:
                log.warning("Empty document skipped: %s", fp.name)
                continue
            docs.append(Document(page_content=content, metadata={"source": fp.name}))

        if not docs:
            raise RuntimeError("All documents were empty after loading. Check .txt contents.")

        return docs

    def _chunk_documents(self, docs: List[Document]) -> List[Document]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )

        chunked: List[Document] = []
        for d in docs:
            pieces = splitter.split_text(d.page_content)
            for i, piece in enumerate(pieces):
                chunked.append(
                    Document(
                        page_content=piece,
                        metadata={**(d.metadata or {}), "chunk": i},
                    )
                )
        return chunked

    def _load_or_build_vectorstore(self) -> FAISS:
        self.faiss_dir.mkdir(parents=True, exist_ok=True)

        index_file = self.faiss_dir / "index.faiss"
        if index_file.exists():
            log.info("Loading FAISS index from %s", self.faiss_dir)
            return FAISS.load_local(
                str(self.faiss_dir),
                self.embeddings,
                allow_dangerous_deserialization=True,
            )

        log.info("Building FAISS index (first run).")

        docs = self._load_documents()
        chunked = self._chunk_documents(docs)

        log.info("RAG chunk_size=%s overlap=%s", self.chunk_size, self.chunk_overlap)
        log.info("RAG produced %d chunks", len(chunked))

        if not chunked:
            raise RuntimeError(
                "No chunks were produced from documents. "
                "Check if the documents have content and chunking parameters are valid."
            )

        vs = FAISS.from_documents(chunked, self.embeddings)
        vs.save_local(str(self.faiss_dir))
        return vs

    def _get_memory(self, client_id: str) -> ConversationBufferMemory:
        if client_id not in self.client_memories:
            mem = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                input_key="question",
                output_key="answer",
            )
            mem.chat_memory.messages.append(self.system_message)
            self.client_memories[client_id] = mem
        return self.client_memories[client_id]

    def answer(self, client_id: str, question: str) -> Tuple[str, List[str]]:
        memory = self._get_memory(client_id)

        chain = ConversationalRetrievalChain.from_llm(
            llm=self.chat,
            retriever=self.retriever,
            memory=memory,
            return_source_documents=True,
        )

        result = chain.invoke({"question": question})
        answer = result.get("answer", "")

        sources: List[str] = []
        for d in result.get("source_documents") or []:
            src = (d.metadata or {}).get("source")
            if src and src not in sources:
                sources.append(src)

        return answer, sources
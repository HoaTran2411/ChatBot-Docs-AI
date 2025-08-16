import os
import json
import pickle
import numpy as np
import faiss
from typing import List, Dict
from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from .embedding_service import embedding_service
from ..utils.file_utils import get_faiss_index_dir, get_file_content

load_dotenv()


class RAGService:
    def __init__(self):
        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.embedding_api_key = (
            os.getenv("AZURE_OPENAI_EMBEDDING_API_KEY") or self.api_key
        )
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION")

        self.chat_model_name = os.getenv("CHAT_MODEL", "gpt-4o-mini")
        self.embedding_model_name = os.getenv(
            "EMBEDDING_MODEL", "text-embedding-3-small"
        )

        # Initialize components
        self.llm = None
        self.embeddings = None
        self.vector_store = None
        self.text_splitter = None
        self.qa_chain = None

        # FAISS index
        self.faiss_index = None
        self.document_chunks = []
        self.chunk_metadata = []

        # Index file paths
        self.faiss_index_dir = get_faiss_index_dir()
        self.index_file = os.path.join(self.faiss_index_dir, "faiss_index.bin")
        self.chunks_file = os.path.join(self.faiss_index_dir, "document_chunks.json")
        self.metadata_file = os.path.join(self.faiss_index_dir, "chunk_metadata.json")

    async def initialize(self):
        try:
            print("🔄 Initializing RAG Service...")

            embedding_service.initialize()

            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", ". ", " ", ""],
            )

            if self.api_key and self.endpoint:
                await self._initialize_openai_proxy()
            else:
                print(
                    "⚠️ API key hoặc endpoint chưa cấu hình, chỉ dùng local embedding service"
                )

            await self._load_faiss_index()

            print("✅ RAG Service initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing RAG Service: {str(e)}")
            raise

    async def _initialize_openai_proxy(self):
        try:
            # Embeddings
            self.embeddings = OpenAIEmbeddings(
                model=self.embedding_model_name,
                openai_api_key=self.embedding_api_key,
                openai_api_base=self.endpoint,
            )
            print(f"✅ Embedding model initialized: {self.embedding_model_name}")

            # Chat model
            self.llm = ChatOpenAI(
                model=self.chat_model_name,
                openai_api_key=self.api_key,
                openai_api_base=self.endpoint,
                temperature=0.1,
                max_tokens=1000,
            )
            print(f"✅ Chat model initialized: {self.chat_model_name}")

        except Exception as e:
            print(f"❌ Error initializing OpenAI proxy: {str(e)}")
            self.embeddings = None
            self.llm = None

    async def _load_faiss_index(self):
        try:
            if (
                os.path.exists(self.index_file)
                and os.path.exists(self.chunks_file)
                and os.path.exists(self.metadata_file)
            ):
                print("📂 Loading existing FAISS index...")

                # Load index
                self.faiss_index = faiss.read_index(self.index_file)

                # Load document chunks
                with open(self.chunks_file, "r", encoding="utf-8") as f:
                    self.document_chunks = json.load(f)

                # Load metadata
                with open(self.metadata_file, "r", encoding="utf-8") as f:
                    self.chunk_metadata = json.load(f)

                print("✅ FAISS index loaded successfully")
            else:
                print("ℹ️ No FAISS index found, starting fresh")
                self.faiss_index = None
                self.document_chunks = []
                self.chunk_metadata = []
        except Exception as e:
            print(f"❌ Error loading FAISS index: {str(e)}")
            self.faiss_index = None
            self.document_chunks = []
            self.chunk_metadata = []

    async def _save_faiss_index(self):
        """Lưu FAISS index và metadata"""
        try:
            # Ensure FAISS index directory exists
            Path(self.faiss_index_dir).mkdir(parents=True, exist_ok=True)
            
            if self.faiss_index is not None:
                faiss.write_index(self.faiss_index, self.index_file)
                
            with open(self.chunks_file, "w", encoding="utf-8") as f:
                json.dump(self.document_chunks, f, ensure_ascii=False, indent=2)
                
            with open(self.metadata_file, "w", encoding="utf-8") as f:
                json.dump(self.chunk_metadata, f, ensure_ascii=False, indent=2)
                
            print("✅ FAISS index saved successfully")
        except Exception as e:
            print(f"❌ Error saving FAISS index: {str(e)}")
            raise

    async def _create_new_faiss_index(self):
        """Tạo FAISS index mới"""
        try:
            # Ensure FAISS index directory exists
            Path(self.faiss_index_dir).mkdir(parents=True, exist_ok=True)
            
            dimension = embedding_service.get_embedding_dimension()
            self.faiss_index = faiss.IndexFlatIP(dimension)
            self.document_chunks = []
            self.chunk_metadata = []
            await self._save_faiss_index()
            print("✅ New FAISS index created")
        except Exception as e:
            print(f"❌ Error creating new FAISS index: {str(e)}")
            raise

    async def add_document(self, file_path: str, filename: str, original_filename: str = None) -> Dict:
        """Thêm tài liệu vào RAG system"""
        try:
            print(f"📄 Adding document: {filename}")
            
            # Đọc nội dung file
            content = get_file_content(file_path)
            if not content:
                raise Exception(f"Không thể đọc nội dung file: {filename}")
            
            # Chunk text
            chunks = self.text_splitter.split_text(content)
            print(f"📝 Split into {len(chunks)} chunks")
            
            # Tạo FAISS index nếu chưa có
            if self.faiss_index is None:
                await self._create_new_faiss_index()
            
            # Generate embeddings
            embeddings = embedding_service.get_embeddings(chunks)
            
            # Add to FAISS index
            self.faiss_index.add(embeddings.astype('float32'))
            
            # Update metadata
            start_idx = len(self.document_chunks)
            for i, chunk in enumerate(chunks):
                metadata = {
                    "filename": filename,
                    "chunk_index": start_idx + i,
                    "file_path": file_path
                }
                if original_filename:
                    metadata["original_filename"] = original_filename
                
                self.document_chunks.append(chunk)
                self.chunk_metadata.append(metadata)
            
            # Save index
            await self._save_faiss_index()
            
            print(f"✅ Document {filename} added successfully")
            return {
                "chunks_added": len(chunks),
                "total_chunks": len(self.document_chunks)
            }
            
        except Exception as e:
            print(f"❌ Error adding document {filename}: {str(e)}")
            raise

    def list_documents(self) -> List[str]:
        """Lấy danh sách tên các tài liệu đã thêm vào RAG"""
        try:
            unique_docs = set()
            for meta in self.chunk_metadata:
                unique_docs.add(meta["filename"])
            return list(unique_docs)
        except Exception as e:
            print(f"❌ Error listing documents: {str(e)}")
            return []

    def get_stats(self) -> Dict:
        """Lấy thống kê RAG system"""
        try:
            total_chunks = len(self.document_chunks)
            unique_docs = len(self.list_documents())
            
            return {
                "total_chunks": total_chunks,
                "unique_documents": unique_docs,
                "index_size": self.faiss_index.ntotal if self.faiss_index else 0,
                "embedding_dimension": embedding_service.get_embedding_dimension()
            }
        except Exception as e:
            print(f"❌ Error getting stats: {str(e)}")
            return {
                "total_chunks": 0,
                "unique_documents": 0,
                "index_size": 0,
                "embedding_dimension": 0
            }

    async def remove_document(self, filename: str) -> bool:
        """Xóa tài liệu khỏi RAG system"""
        try:
            print(f"🗑️ Removing document: {filename}")
            
            # Tìm các chunk thuộc về document này
            chunks_to_remove = []
            for i, meta in enumerate(self.chunk_metadata):
                if meta["filename"] == filename:
                    chunks_to_remove.append(i)
            
            if not chunks_to_remove:
                print(f"⚠️ Document {filename} not found in RAG system")
                return False
            
            # Tạo index mới không bao gồm chunks của document này
            dimension = embedding_service.get_embedding_dimension()
            new_index = faiss.IndexFlatIP(dimension)
            
            new_chunks = []
            new_metadata = []
            
            for i, (chunk, meta) in enumerate(zip(self.document_chunks, self.chunk_metadata)):
                if i not in chunks_to_remove:
                    # Generate embedding cho chunk này
                    embedding = embedding_service.get_single_embedding(chunk)
                    new_index.add(embedding.reshape(1, -1).astype('float32'))
                    new_chunks.append(chunk)
                    new_metadata.append(meta)
            
            # Cập nhật index và metadata
            self.faiss_index = new_index
            self.document_chunks = new_chunks
            self.chunk_metadata = new_metadata
            
            # Lưu index mới
            await self._save_faiss_index()
            
            print(f"✅ Document {filename} removed successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error removing document {filename}: {str(e)}")
            return False

    async def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Tìm kiếm trong RAG system"""
        try:
            print(f"🔍 Searching for: '{query}'")
            print(f"📊 FAISS index status: {'Available' if self.faiss_index else 'Not available'}")
            print(f"📊 FAISS index total: {self.faiss_index.ntotal if self.faiss_index else 0}")
            
            if not self.faiss_index or self.faiss_index.ntotal == 0:
                print("⚠️ No FAISS index available or empty")
                return []
            
            # Generate query embedding
            print("🔄 Generating query embedding...")
            query_embedding = embedding_service.get_single_embedding(query)
            print(f"✅ Query embedding shape: {query_embedding.shape}")
            
            # Search in FAISS index with higher top_k for better filtering
            search_k = min(top_k * 3, self.faiss_index.ntotal)  # Get more candidates
            print("🔍 Searching in FAISS index...")
            scores, indices = self.faiss_index.search(
                query_embedding.reshape(1, -1).astype('float32'), 
                search_k
            )
            print(f"✅ Search completed. Scores: {scores[0]}, Indices: {indices[0]}")
            
            # Filter results by relevance score threshold
            results = []
            min_score_threshold = 0.1  # Minimum similarity score
            
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.document_chunks) and score > min_score_threshold:
                    results.append({
                        "chunk": self.document_chunks[idx],
                        "score": float(score),
                        "metadata": self.chunk_metadata[idx]
                    })
            
            # Sort by score and take top_k
            results.sort(key=lambda x: x["score"], reverse=True)
            results = results[:top_k]
            
            print(f"✅ Returning {len(results)} relevant results")
            return results
            
        except Exception as e:
            print(f"❌ Error searching: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

    async def query(self, question: str, top_k: int = 5) -> Dict:
        """Query RAG system với câu hỏi và trả về câu trả lời"""
        try:
            print(f"🔍 Querying RAG system: '{question}'")
            print(f"📊 Total chunks available: {len(self.document_chunks)}")
            
            # Search relevant chunks
            search_results = await self.search(question, top_k)
            print(f"🔎 Found {len(search_results)} relevant chunks")
            
            if not search_results:
                print("⚠️ No relevant chunks found")
                return {
                    "answer": "Xin lỗi, tôi không tìm thấy thông tin liên quan trong tài liệu. Vui lòng thử câu hỏi khác hoặc upload thêm tài liệu.",
                    "sources": [],
                    "chunks_used": 0,
                    "total_chunks": len(self.document_chunks)
                }
            
            # Prepare context from search results with file information
            context_parts = []
            file_info = {}
            
            for result in search_results:
                filename = result["metadata"]["filename"]
                original_filename = result["metadata"].get("original_filename", filename)
                
                if filename not in file_info:
                    file_info[filename] = original_filename
                
                context_parts.append(f"[File: {original_filename}]\n{result['chunk']}")
            
            context = "\n\n".join(context_parts)
            
            # Add file list to context if asking about files
            if any(keyword in question.lower() for keyword in ["tên file", "file nào", "tài liệu nào"]):
                file_list = "\n\nDanh sách file có trong hệ thống:\n"
                for filename, original_name in file_info.items():
                    file_list += f"- {original_name}\n"
                context = file_list + "\n\n" + context
            
            # Generate answer using LLM if available
            if self.llm:
                try:
                    from langchain_core.prompts import ChatPromptTemplate
                    
                    prompt = ChatPromptTemplate.from_template("""
                    Bạn là một trợ lý AI chuyên về tìm kiếm và trả lời dựa trên tài liệu. Hãy tập trung vào việc tìm kiếm thông tin cụ thể trong tài liệu được cung cấp.

                    Thông tin từ tài liệu:
                    {context}

                    Câu hỏi của người dùng: {question}

                    Hướng dẫn trả lời:
                    1. Tìm kiếm thông tin cụ thể liên quan đến câu hỏi trong tài liệu
                    2. Trả lời dựa trên thông tin tìm được, không dựa vào kiến thức chung
                    3. Nếu tìm thấy thông tin, hãy trích dẫn cụ thể từ tài liệu
                    4. Nếu câu hỏi về "nội dung tài liệu", "thông tin trong tài liệu", hãy tóm tắt nội dung chính
                    5. Nếu câu hỏi về "tên file", hãy liệt kê tên các file có trong tài liệu
                    6. Nếu không tìm thấy thông tin liên quan, hãy nói rõ "Không tìm thấy thông tin này trong tài liệu"
                    7. Không sử dụng thông tin từ cuộc trò chuyện trước đó, chỉ dựa vào tài liệu hiện tại

                    Trả lời:
                    """)
                    
                    chain = prompt | self.llm
                    response = await chain.ainvoke({
                        "context": context,
                        "question": question
                    })
                    
                    answer = response.content
                    
                except Exception as e:
                    print(f"❌ Error generating answer with LLM: {str(e)}")
                    answer = f"Dựa trên thông tin tìm được, đây là những điểm chính:\n\n{context[:500]}..."
            else:
                # Fallback: return context if no LLM available
                answer = f"Dựa trên thông tin tìm được, đây là những điểm chính:\n\n{context[:500]}..."
            
            # Prepare sources
            sources = []
            for result in search_results:
                sources.append({
                    "content": result["chunk"][:200] + "...",
                    "filename": result["metadata"]["filename"],
                    "score": result["score"]
                })
            
            return {
                "answer": answer,
                "sources": sources,
                "chunks_used": len(search_results),
                "total_chunks": len(self.document_chunks)
            }
            
        except Exception as e:
            print(f"❌ Error querying RAG system: {str(e)}")
            return {
                "answer": f"Xin lỗi, có lỗi xảy ra khi xử lý câu hỏi: {str(e)}",
                "sources": [],
                "chunks_used": 0,
                "total_chunks": len(self.document_chunks)
            }


rag_service = RAGService()

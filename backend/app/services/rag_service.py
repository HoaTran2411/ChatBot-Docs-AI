import os
import json
import pickle
import numpy as np
import faiss
from typing import List, Dict, Optional
from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, AzureOpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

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

            try:
                embedding_service.initialize()
                print("✅ Embedding service initialized")
            except Exception as e:
                print(f"⚠️ Warning: Could not initialize embedding service: {e}")

            try:
                self.text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1000,
                    chunk_overlap=200,
                    length_function=len,
                    separators=["\n\n", "\n", ". ", " ", ""],
                )
                print("✅ Text splitter initialized")
            except Exception as e:
                print(f"⚠️ Warning: Could not initialize text splitter: {e}")

            if self.api_key and self.endpoint:
                try:
                    await self._initialize_openai_proxy()
                    print("✅ Azure OpenAI Chat initialized")
                except Exception as e:
                    print(f"⚠️ Warning: Could not initialize Azure OpenAI Chat: {e}")
            else:
                print(
                    "⚠️ API key hoặc endpoint chưa cấu hình, chỉ dùng local embedding service"
                )

            try:
                await self._load_faiss_index()
                print("✅ FAISS index loaded")
            except Exception as e:
                print(f"⚠️ Warning: Could not load FAISS index: {e}")

            print("✅ RAG Service initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing RAG Service: {str(e)}")
            import traceback
            traceback.print_exc()
            # Don't raise the error, just log it
            print("⚠️ RAG Service initialization failed, but continuing...")

    async def _initialize_openai_proxy(self):
        try:
            # Embeddings - Sử dụng AzureOpenAIEmbeddings
            self.embeddings = AzureOpenAIEmbeddings(
                azure_deployment="text-embedding-3-small",
                openai_api_key=self.embedding_api_key,
                azure_endpoint=self.endpoint,
                openai_api_version=self.api_version,
                chunk_size=1000,
            )

            # Chat model
            self.llm = ChatOpenAI(
                azure_deployment=self.chat_model_name,
                openai_api_type="azure",
                openai_api_key=self.api_key,
                azure_endpoint=self.endpoint,
                openai_api_version=self.api_version,
                temperature=0.7,
                max_tokens=2000,
                streaming=False,
            )

            print(f"✅ Azure OpenAI initialized with model: {self.chat_model_name}")
            
        except Exception as e:
            print(f"❌ Error initializing Azure OpenAI: {str(e)}")
            raise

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

    def list_documents(self) -> List[Dict]:
        """Lấy danh sách tất cả tài liệu đã upload với thông tin chi tiết"""
        try:
            documents = {}
            for meta in self.chunk_metadata:
                filename = meta["filename"]
                original_filename = meta.get("original_filename", filename)
                
                if filename not in documents:
                    documents[filename] = {
                        "filename": filename,
                        "original_filename": original_filename,
                        "chunk_count": 0,
                        "file_type": filename.split('.')[-1].upper() if '.' in filename else "UNKNOWN"
                    }
                
                documents[filename]["chunk_count"] += 1
            
            return list(documents.values())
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
            
            if not self.faiss_index or self.faiss_index.ntotal == 0:
                print("⚠️ No FAISS index available or empty")
                return []
            
            # Generate query embedding
            query_embedding = embedding_service.get_single_embedding(query)
            
            # Search in FAISS index
            search_k = min(top_k * 3, self.faiss_index.ntotal)
            scores, indices = self.faiss_index.search(
                query_embedding.reshape(1, -1).astype('float32'), 
                search_k
            )
            
            # Filter results by relevance score threshold
            results = []
            min_score_threshold = 0.1
            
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
            return []

    async def query_with_azure_chat(self, question: str, search_results: List[Dict], conversation_context: str = "") -> Dict:
        """
        Xử lý câu hỏi thông qua Azure OpenAI Chat với kết quả RAG search
        """
        try:
            if not self.llm:
                return {
                    "answer": "Xin lỗi, Azure OpenAI Chat chưa được khởi tạo. Vui lòng kiểm tra cấu hình.",
                    "sources": [],
                    "chunks_used": len(search_results),
                    "total_chunks": len(self.document_chunks),
                    "processing_method": "fallback"
                }

            # Chuẩn bị context từ kết quả RAG search
            context_parts = []
            file_info = {}
            
            for result in search_results:
                filename = result["metadata"]["filename"]
                original_filename = result["metadata"].get("original_filename", filename)
                
                if filename not in file_info:
                    file_info[filename] = original_filename
                
                context_parts.append(f"[File: {original_filename}]\n{result['chunk']}")
            
            context = "\n\n".join(context_parts)
            
            # Tạo system prompt cho Azure OpenAI
            system_prompt = """Bạn là một trợ lý AI chuyên về tìm kiếm và trả lời dựa trên tài liệu dự án. 

HƯỚNG DẪN QUAN TRỌNG:
1. **CHỈ trả lời dựa trên thông tin từ tài liệu dự án được cung cấp**
2. **KHÔNG sử dụng kiến thức chung hoặc thông tin bên ngoài**
3. **Nếu không tìm thấy thông tin trong tài liệu**: Nói rõ "Không tìm thấy thông tin này trong tài liệu dự án"
4. **Luôn nhắc nhở rằng bạn chỉ trả lời dựa trên tài liệu dự án**
5. **Sử dụng context từ cuộc trò chuyện trước đó nếu có để hiểu rõ hơn**
6. **Không trích dẫn nguyên văn, hãy diễn đạt lại bằng lời của bạn**
7. **Trả lời ngắn gọn, súc tích và dễ hiểu**

Thông tin từ tài liệu dự án:
{context}

Lịch sử hội thoại trước đó:
{conversation_history}

Câu hỏi của người dùng: {question}

Hãy trả lời dựa trên thông tin từ tài liệu dự án:"""

            # Chuẩn bị conversation history
            conversation_history = conversation_context if conversation_context else "Chưa có lịch sử hội thoại trước đó."
            
            # Tạo messages cho Azure OpenAI
            messages = [
                SystemMessage(content=system_prompt.format(
                    context=context,
                    conversation_history=conversation_history,
                    question=question
                )),
                HumanMessage(content=question)
            ]

            print(f"🤖 Sending to Azure OpenAI Chat with {len(search_results)} search results")
            
            # Gọi Azure OpenAI Chat
            response = await self.llm.ainvoke(messages)
            
            answer = response.content
            
            print(f"✅ Azure OpenAI Chat response received: {len(answer)} characters")
            
            # Chuẩn bị sources
            sources = []
            for result in search_results:
                sources.append({
                    "content": result["chunk"][:200] + "...",
                    "filename": result["metadata"]["filename"],
                    "original_filename": result["metadata"].get("original_filename", result["metadata"]["filename"]),
                    "score": result["score"]
                })
            
            return {
                "answer": answer,
                "sources": sources,
                "chunks_used": len(search_results),
                "total_chunks": len(self.document_chunks),
                "processing_method": "azure_openai_chat",
                "model_used": self.chat_model_name
            }
            
        except Exception as e:
            print(f"❌ Error in Azure OpenAI Chat processing: {str(e)}")
            # Fallback to basic context return
            return {
                "answer": f"Dựa trên thông tin tìm được từ tài liệu dự án, đây là những điểm chính:\n\n{context[:500]}...\n\n⚠️ Có lỗi khi xử lý với Azure OpenAI Chat: {str(e)}",
                "sources": [],
                "chunks_used": len(search_results),
                "total_chunks": len(self.document_chunks),
                "processing_method": "fallback_with_error"
            }

    async def query(self, question: str, top_k: int = 5, conversation_context: str = "") -> Dict:
        """
        Query RAG system với tích hợp Azure OpenAI Chat
        """
        try:
            print(f"🔍 Querying RAG system: {question[:100]}...")
            
            # Check if asking for file list
            question_lower = question.lower().strip()
            is_asking_for_files = any(keyword in question_lower for keyword in [
                "danh sách", "list", "tài liệu", "documents", "files", "có bao nhiêu", "upload"
            ])
            
            # Check if asking for summary
            is_asking_for_summary = any(keyword in question_lower for keyword in [
                "tóm tắt", "summary", "tổng kết", "tổng quan"
            ])
            
            # Handle file list request
            if is_asking_for_files:
                documents = self.list_documents()
                if documents:
                    file_list = f"📚 **Danh sách tài liệu hiện có trong hệ thống ({len(documents)} tài liệu):**\n\n"
                    for i, doc in enumerate(documents, 1):
                        file_list += f"{i}. **{doc['original_filename']}**\n"
                        file_list += f"   - Loại file: {doc['file_type']}\n"
                        file_list += f"   - Chunks trong RAG: {doc['chunk_count']}\n\n"
                    
                    return {
                        "answer": file_list,
                        "sources": [{"content": f"Document: {doc['original_filename']}", "filename": doc['filename'], "score": 1.0} for doc in documents],
                        "chunks_used": 0,
                        "total_chunks": len(self.document_chunks),
                        "processing_method": "file_list"
                    }
                else:
                    return {
                        "answer": "Hiện tại chưa có tài liệu nào được upload vào hệ thống. Vui lòng upload một số tài liệu để bắt đầu.",
                        "sources": [],
                        "chunks_used": 0,
                        "total_chunks": 0,
                        "processing_method": "no_documents"
                    }
            
            # Search relevant chunks
            search_results = await self.search(question, top_k)
            
            # If no search results and not asking for files, return project-only message
            if not search_results:
                return {
                    "answer": "Xin lỗi, tôi chỉ có thể trả lời dựa trên tài liệu dự án đã được tải lên. Tôi không tìm thấy thông tin liên quan đến câu hỏi của bạn trong tài liệu hiện có.",
                    "sources": [],
                    "chunks_used": 0,
                    "total_chunks": len(self.document_chunks),
                    "processing_method": "no_search_results"
                }
            
            # Handle summary requests
            if is_asking_for_summary and search_results:
                try:
                    # Try to find document name from conversation context or question
                    target_filename = None
                    target_original_filename = None
                    
                    # First, check conversation context for document references
                    if conversation_context:
                        # Look for document names mentioned in previous conversation
                        for meta in self.chunk_metadata:
                            filename = meta["filename"]
                            original_filename = meta.get("original_filename", filename)
                            
                            # Check if document name appears in context
                            if original_filename.lower() in conversation_context.lower():
                                target_filename = filename
                                target_original_filename = original_filename
                                print(f"✅ Found document from conversation context: {original_filename}")
                                break
                    
                    # If no document found in context, try to find by question content
                    if not target_filename:
                        for result in search_results:
                            filename = result["metadata"]["filename"]
                            original_filename = result["metadata"].get("original_filename", filename)
                            
                            # Check if the question contains parts of the document name
                            if any(name_part in question_lower for name_part in original_filename.lower().split()):
                                target_filename = filename
                                target_original_filename = original_filename
                                print(f"✅ Found document by name in question: {original_filename}")
                                break
                    
                    # If still no document found, use the first result
                    if not target_filename:
                        target_filename = search_results[0]["metadata"]["filename"]
                        target_original_filename = search_results[0]["metadata"].get("original_filename", target_filename)
                        print(f"⚠️ Using first result as fallback: {target_original_filename}")
                    
                    # Generate summary for the document
                    summary_result = await self.summarize_document(target_filename)
                    return {
                        "answer": summary_result["summary"],
                        "sources": [{"content": f"Document: {target_original_filename}", "filename": target_filename, "score": 1.0}],
                        "chunks_used": summary_result["chunks_used"],
                        "total_chunks": len(self.document_chunks),
                        "processing_method": "document_summary"
                    }
                    
                except Exception as e:
                    print(f"❌ Error handling summary request: {str(e)}")
                    # Continue with normal processing if summary fails
            
            # Sử dụng Azure OpenAI Chat để xử lý kết quả RAG
            print(f"🚀 Processing with Azure OpenAI Chat after RAG search...")
            return await self.query_with_azure_chat(question, search_results, conversation_context)
            
        except Exception as e:
            print(f"❌ Error querying RAG system: {str(e)}")
            return {
                "answer": f"Xin lỗi, có lỗi xảy ra khi xử lý câu hỏi: {str(e)}",
                "sources": [],
                "chunks_used": 0,
                "total_chunks": len(self.document_chunks),
                "processing_method": "error"
            }

    async def summarize_document(self, document_name: str) -> Dict:
        """Tóm tắt nội dung một tài liệu cụ thể"""
        try:
            print(f"📝 Summarizing document: {document_name}")
            
            # Find document by name (support both filename and original_filename)
            target_filename = None
            target_original_filename = None
            
            for meta in self.chunk_metadata:
                filename = meta["filename"]
                original_filename = meta.get("original_filename", filename)
                
                if filename == document_name or original_filename == document_name:
                    target_filename = filename
                    target_original_filename = original_filename
                    break
            
            if not target_filename:
                return {
                    "summary": f"Không tìm thấy tài liệu '{document_name}' trong hệ thống",
                    "chunks_used": 0
                }
            
            # Get all chunks for this document
            doc_chunks = []
            for i, meta in enumerate(self.chunk_metadata):
                if meta["filename"] == target_filename:
                    doc_chunks.append(self.document_chunks[i])
            
            if not doc_chunks:
                return {
                    "summary": f"Không tìm thấy nội dung cho tài liệu {target_original_filename}",
                    "chunks_used": 0
                }
            
            # Combine all chunks
            full_content = "\n\n".join(doc_chunks)
            
            if self.llm:
                try:
                    from langchain_core.prompts import ChatPromptTemplate
                    
                    prompt = ChatPromptTemplate.from_template("""
                    Bạn là một trợ lý AI chuyên về tóm tắt tài liệu dự án. Hãy tóm tắt nội dung chính của tài liệu sau:

                    Nội dung tài liệu:
                    {content}

                    Hướng dẫn tóm tắt:
                    1. Tóm tắt ngắn gọn nhưng đầy đủ nội dung chính
                    2. Nêu rõ các điểm quan trọng và mục tiêu chính
                    3. Sử dụng ngôn ngữ rõ ràng, dễ hiểu
                    4. Tập trung vào thông tin liên quan đến dự án
                    5. Độ dài tóm tắt khoảng 200-300 từ
                    6. Không hiển thị metadata như tác giả, editor, website, line numbers
                    7. Chỉ tóm tắt nội dung chính của tài liệu

                    Tóm tắt:
                    """)
                    
                    chain = prompt | self.llm
                    response = await chain.ainvoke({
                        "content": full_content
                    })
                    
                    summary = response.content
                    
                except Exception as e:
                    print(f"❌ Error generating summary with LLM: {str(e)}")
                    # Clean content and create simple summary
                    clean_content = []
                    for line in full_content.split('\n'):
                        line = line.strip()
                        if line and not any(meta in line.lower() for meta in [
                            'tác giả:', 'edit epub:', 'ebook miễn phí', 'www.', '.com', ':', '(', ')'
                        ]):
                            clean_content.append(line)
                    
                    clean_text = '\n'.join(clean_content)
                    summary = f"Tóm tắt {target_original_filename}:\n\n{clean_text[:300]}..."
            else:
                # Fallback: create simple summary
                clean_content = []
                for line in full_content.split('\n'):
                    line = line.strip()
                    if line and not any(meta in line.lower() for meta in [
                        'tác giả:', 'edit epub:', 'ebook miễn phí', 'www.', '.com', ':', '(', ')'
                    ]):
                        clean_content.append(line)
                
                clean_text = '\n'.join(clean_content)
                summary = f"Tóm tắt {target_original_filename}:\n\n{clean_text[:300]}..."
            
            return {
                "summary": summary,
                "chunks_used": len(doc_chunks),
                "document_name": target_original_filename
            }
            
        except Exception as e:
            print(f"❌ Error summarizing document: {str(e)}")
            return {
                "summary": f"Xin lỗi, có lỗi xảy ra khi tóm tắt tài liệu: {str(e)}",
                "chunks_used": 0
            }

    async def search_documents(self, query: str, top_k: int = 10) -> Dict:
        """Tìm kiếm và trả về danh sách tài liệu có nội dung liên quan đến query"""
        try:
            print(f"🔍 Advanced search: '{query}'")
            
            # Search relevant chunks
            search_results = await self.search(query, top_k)
            
            if not search_results:
                return {
                    "results": [],
                    "total_found": 0,
                    "message": "Không tìm thấy kết quả nào phù hợp trong tài liệu dự án"
                }
            
            # Group results by document
            results_by_doc = {}
            for result in search_results:
                filename = result["metadata"]["filename"]
                original_filename = result["metadata"].get("original_filename", filename)
                
                if filename not in results_by_doc:
                    results_by_doc[filename] = {
                        "original_filename": original_filename,
                        "chunks": [],
                        "total_score": 0
                    }
                
                results_by_doc[filename]["chunks"].append({
                    "content": result["chunk"],
                    "score": result["score"]
                })
                results_by_doc[filename]["total_score"] += result["score"]
            
            # Sort documents by relevance
            sorted_docs = sorted(
                results_by_doc.items(),
                key=lambda x: x[1]["total_score"],
                reverse=True
            )
            
            # Format results
            formatted_results = []
            for filename, doc_info in sorted_docs:
                formatted_results.append({
                    "filename": filename,
                    "original_filename": doc_info["original_filename"],
                    "chunks": doc_info["chunks"],
                    "total_score": doc_info["total_score"],
                    "chunk_count": len(doc_info["chunks"])
                })
            
            return {
                "results": formatted_results,
                "total_found": len(formatted_results),
                "query": query,
                "message": f"Tìm thấy {len(formatted_results)} tài liệu liên quan đến '{query}'"
            }
            
        except Exception as e:
            print(f"❌ Error in advanced search: {str(e)}")
            return {
                "results": [],
                "total_found": 0,
                "message": f"Xin lỗi, có lỗi xảy ra khi tìm kiếm: {str(e)}"
            }


rag_service = RAGService()

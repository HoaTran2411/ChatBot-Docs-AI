import os
import numpy as np
from typing import List
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

class EmbeddingService:
    def __init__(self):
        # Client chỉ dùng embedding key
        api_key = os.getenv("AZURE_OPENAI_EMBEDDING_API_KEY", os.getenv("AZURE_OPENAI_API_KEY"))
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        
        if api_key and endpoint:
            self.client = AzureOpenAI(
                api_key=api_key,
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
                azure_endpoint=endpoint
            )
        else:
            self.client = None

        # Luôn lấy từ EMBEDDING_MODEL (không còn fallback deployment name)
        self.model_name = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

        # Set dimension theo model
        if "large" in self.model_name:
            self.embedding_dimension = 3072
        else:
            self.embedding_dimension = 1536

    def initialize(self):
        print(f"🔄 Using Azure OpenAI embedding model: {self.model_name}")
        print(f"✅ Embedding dimension set to: {self.embedding_dimension}")

    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        try:
            if not self.client:
                # Fallback: return random embeddings if no client available
                print("⚠️ No Azure OpenAI client available, using random embeddings")
                dimension = self.embedding_dimension
                return np.random.rand(len(texts), dimension).astype('float32')
            
            response = self.client.embeddings.create(
                model=self.model_name,
                input=texts
            )
            embeddings = [d.embedding for d in response.data]
            return np.array(embeddings)
        except Exception as e:
            print(f"❌ Error generating embeddings: {str(e)}")
            # Fallback: return random embeddings on error
            dimension = self.embedding_dimension
            return np.random.rand(len(texts), dimension).astype('float32')

    def get_single_embedding(self, text: str) -> np.ndarray:
        print(f"🔄 Getting single embedding for: '{text[:50]}...'")
        result = self.get_embeddings([text])[0]
        print(f"✅ Single embedding shape: {result.shape}")
        return result

    def get_embedding_dimension(self) -> int:
        return self.embedding_dimension

    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        norm1, norm2 = np.linalg.norm(embedding1), np.linalg.norm(embedding2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return float(np.dot(embedding1, embedding2) / (norm1 * norm2))

    def batch_similarity(self, query_embedding: np.ndarray, document_embeddings: np.ndarray) -> np.ndarray:
        query_norm = np.linalg.norm(query_embedding)
        if query_norm == 0:
            return np.zeros(len(document_embeddings))
        doc_norms = np.linalg.norm(document_embeddings, axis=1)
        doc_norms = np.where(doc_norms == 0, 1, doc_norms)
        return np.dot(document_embeddings, query_embedding) / (doc_norms * query_norm)

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        if len(text) <= chunk_size:
            return [text]
        chunks, start = [], 0
        while start < len(text):
            end = start + chunk_size
            if end < len(text):
                for i in range(end, max(start, end - 100), -1):
                    if text[i] in ".!?\n":
                        end = i + 1
                        break
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start = end - overlap
            if start >= len(text):
                break
        return chunks

    def get_model_info(self) -> dict:
        return {
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dimension,
            "is_initialized": True
        }

# Global instance
embedding_service = EmbeddingService()
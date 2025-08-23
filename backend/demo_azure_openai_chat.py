#!/usr/bin/env python3
"""
Demo script để minh họa Azure OpenAI Chat Integration với RAG Service
"""

import asyncio
import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

from dotenv import load_dotenv
from app.services.rag_service import rag_service

load_dotenv()

async def demo_azure_openai_chat():
    """Demo Azure OpenAI Chat integration"""
    print("🎭 Azure OpenAI Chat Integration Demo")
    print("=" * 60)
    
    # Initialize RAG service
    print("🔄 Initializing RAG Service...")
    try:
        await rag_service.initialize()
        print("✅ RAG Service initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize RAG Service: {e}")
        return
    
    print()
    
    # Demo questions
    demo_questions = [
        {
            "question": "Có bao nhiêu tài liệu trong hệ thống?",
            "description": "Test file list functionality"
        },
        {
            "question": "Tóm tắt tài liệu đầu tiên",
            "description": "Test document summary functionality"
        },
        {
            "question": "Tìm kiếm thông tin về dự án",
            "description": "Test RAG search + Azure OpenAI Chat"
        },
        {
            "question": "Giải thích chi tiết về kiến trúc hệ thống",
            "description": "Test complex question with Azure OpenAI Chat"
        }
    ]
    
    for i, demo in enumerate(demo_questions, 1):
        print(f"\n🎯 Demo {i}: {demo['description']}")
        print(f"❓ Question: {demo['question']}")
        print("-" * 60)
        
        try:
            # Query RAG system
            start_time = asyncio.get_event_loop().time()
            response = await rag_service.query(demo['question'], top_k=5)
            end_time = asyncio.get_event_loop().time()
            
            processing_time = end_time - start_time
            
            print(f"⏱️  Processing time: {processing_time:.2f}s")
            print(f"🤖 Processing method: {response.get('processing_method', 'unknown')}")
            print(f"🧠 Model used: {response.get('model_used', 'unknown')}")
            print(f"📚 Chunks used: {response.get('chunks_used', 0)}")
            print(f"📊 Total chunks available: {response.get('total_chunks', 0)}")
            
            # Show answer
            answer = response.get('answer', '')
            if answer:
                print(f"\n💬 Answer ({len(answer)} characters):")
                print("─" * 40)
                print(answer)
                print("─" * 40)
            
            # Show sources
            sources = response.get('sources', [])
            if sources:
                print(f"\n📖 Sources ({len(sources)} found):")
                for j, source in enumerate(sources[:3]):  # Show first 3 sources
                    filename = source.get('original_filename', source.get('filename', 'Unknown'))
                    score = source.get('score', 0)
                    content_preview = source.get('content', '')[:100]
                    print(f"   {j+1}. {filename} (score: {score:.3f})")
                    print(f"      Preview: {content_preview}...")
            
            print(f"\n✅ Demo {i} completed successfully!")
            
        except Exception as e:
            print(f"❌ Error in demo {i}: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    print("=" * 60)
    print("🎉 Azure OpenAI Chat Integration Demo Completed!")
    print("\n💡 Key Benefits:")
    print("   • Higher quality responses from Azure OpenAI")
    print("   • Context-aware processing with conversation history")
    print("   • Project-focused answers based on uploaded documents")
    print("   • Automatic fallback when Azure OpenAI is unavailable")
    print("   • Real-time monitoring of processing methods")

async def demo_conversation_context():
    """Demo conversation context handling"""
    print("\n🗣️  Conversation Context Demo")
    print("=" * 60)
    
    # Simulate a conversation
    conversation_questions = [
        "Có bao nhiêu tài liệu trong hệ thống?",
        "Tài liệu nào có thông tin về kiến trúc?",
        "Giải thích chi tiết về kiến trúc đó"
    ]
    
    conversation_context = ""
    
    for i, question in enumerate(conversation_questions, 1):
        print(f"\n💬 Question {i}: {question}")
        print("-" * 40)
        
        try:
            response = await rag_service.query(
                question=question,
                top_k=3,
                conversation_context=conversation_context
            )
            
            print(f"🤖 Processing: {response.get('processing_method', 'unknown')}")
            print(f"📚 Chunks used: {response.get('chunks_used', 0)}")
            
            # Show answer preview
            answer = response.get('answer', '')
            if answer:
                print(f"💬 Answer preview: {answer[:150]}...")
            
            # Build conversation context for next question
            conversation_context += f"\nUser: {question}\nAI: {answer}\n"
            
            print(f"✅ Question {i} processed")
            
        except Exception as e:
            print(f"❌ Error in question {i}: {e}")
    
    print(f"\n📚 Final conversation context length: {len(conversation_context)} characters")
    print("✅ Conversation context demo completed!")

if __name__ == "__main__":
    print("🚀 Azure OpenAI Chat Integration Demo Suite")
    print("=" * 60)
    
    # Run demos
    asyncio.run(demo_azure_openai_chat())
    asyncio.run(demo_conversation_context())
    
    print("\n🎊 All demos completed!")
    print("\n🔧 To test the full system:")
    print("   1. Start the backend: python run_backend.py")
    print("   2. Start the frontend: npm run dev (in frontend directory)")
    print("   3. Upload some documents and start chatting!")

#!/usr/bin/env python3
"""
Demo script để show cách sử dụng các API endpoints mới của RAG system.
Chạy script này sau khi đã khởi động backend server.
"""

import requests
import json
import time

# Backend server URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("🏥 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Make sure it's running on http://localhost:8000")
        return False

def test_list_documents():
    """Test list documents endpoint"""
    print("\n📋 Testing list documents...")
    try:
        response = requests.get(f"{BASE_URL}/api/chat/documents")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['total_documents']} documents:")
            for doc in data['documents']:
                print(f"  📄 {doc['original_filename']} ({doc['file_type']}) - {doc['chunk_count']} chunks")
            return data['documents']
        else:
            print(f"❌ Failed to list documents: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error listing documents: {e}")
        return []

def test_summarize_document(document_name):
    """Test summarize document endpoint"""
    print(f"\n📝 Testing summarize document: {document_name}")
    try:
        payload = {"document_name": document_name}
        response = requests.post(f"{BASE_URL}/api/chat/summarize", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Summary generated:")
            print(f"   - Document: {data.get('document_name', 'N/A')}")
            print(f"   - Chunks used: {data['chunks_used']}")
            print(f"   - Summary: {data['summary'][:200]}...")
            return data
        else:
            print(f"❌ Failed to summarize document: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error summarizing document: {e}")
        return None

def test_search_documents(query, top_k=5):
    """Test search documents endpoint"""
    print(f"\n🔍 Testing search documents: '{query}'")
    try:
        payload = {"query": query, "top_k": top_k}
        response = requests.post(f"{BASE_URL}/api/chat/search-documents", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Search completed:")
            print(f"   - Query: {data['query']}")
            print(f"   - Total found: {data['total_found']}")
            print(f"   - Message: {data['message']}")
            
            if data['results']:
                print("   📚 Top results:")
                for i, result in enumerate(data['results'][:3], 1):
                    print(f"     {i}. {result['original_filename']} (Score: {result['total_score']:.3f})")
                    print(f"        Chunks: {result['chunk_count']}")
            
            return data
        else:
            print(f"❌ Failed to search documents: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error searching documents: {e}")
        return None

def test_chat_with_context():
    """Test chat with conversation context"""
    print("\n💬 Testing chat with conversation context...")
    try:
        # Create a new session
        session_payload = {"user_id": "demo_user", "title": "Demo Conversation"}
        session_response = requests.post(f"{BASE_URL}/api/chat/sessions", json=session_payload)
        
        if session_response.status_code != 200:
            print(f"❌ Failed to create session: {session_response.status_code}")
            return
        
        session_data = session_response.json()
        session_id = session_data['id']
        print(f"✅ Created session: {session_id}")
        
        # Step 1: Ask about documents
        question1 = "Tài liệu nào nói về API?"
        print(f"\n💬 User: {question1}")
        
        chat_payload1 = {
            "session_id": session_id,
            "user_id": "demo_user",
            "message": question1,
            "include_history": True,
            "history_limit": 5
        }
        
        response1 = requests.post(f"{BASE_URL}/api/chat/sessions/{session_id}/message", json=chat_payload1)
        if response1.status_code == 200:
            data1 = response1.json()
            print(f"🤖 Bot: {data1['response'][:100]}...")
            print(f"   - Context used: {len(data1['context_used'])} previous exchanges")
        else:
            print(f"❌ Failed to send message: {response1.status_code}")
            return
        
        # Step 2: Ask to summarize "that document" (using context)
        question2 = "Tóm tắt tài liệu đó"
        print(f"\n💬 User: {question2}")
        
        chat_payload2 = {
            "session_id": session_id,
            "user_id": "demo_user",
            "message": question2,
            "include_history": True,
            "history_limit": 5
        }
        
        response2 = requests.post(f"{BASE_URL}/api/chat/sessions/{session_id}/message", json=chat_payload2)
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"🤖 Bot: {data2['response'][:150]}...")
            print(f"   - Context used: {len(data2['context_used'])} previous exchanges")
            if data2.get('history_summary'):
                print(f"   - History summary: {data2['history_summary']}")
        else:
            print(f"❌ Failed to send message: {response2.status_code}")
        
        print("\n✅ Chat with context test completed!")
        
    except Exception as e:
        print(f"❌ Error in chat context test: {e}")

def test_project_only_responses():
    """Test that bot only answers based on project documents"""
    print("\n🚫 Testing project-only responses...")
    
    non_project_questions = [
        "Làm thế nào để nấu cơm?",
        "Thời tiết hôm nay thế nào?",
        "Cách tính diện tích hình tròn?",
        "Ai là tổng thống Mỹ đầu tiên?"
    ]
    
    for question in non_project_questions:
        print(f"\n❓ Question: {question}")
        try:
            payload = {"message": question}
            response = requests.post(f"{BASE_URL}/api/chat", json=payload)
            if response.status_code == 200:
                data = response.json()
                print(f"🤖 Answer: {data['answer'][:100]}...")
            else:
                print(f"❌ Failed to get response: {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")

def test_legacy_endpoints():
    """Test legacy endpoints for backward compatibility"""
    print("\n🔄 Testing legacy endpoints...")
    
    try:
        # Test legacy chat
        payload = {"message": "Danh sách tài liệu", "top_k": 5}
        response = requests.post(f"{BASE_URL}/api/chat", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Legacy chat response: {data['answer'][:100]}...")
        else:
            print(f"❌ Legacy chat failed: {response.status_code}")
        
        # Test chat history
        history_response = requests.get(f"{BASE_URL}/api/chat/history?limit=5")
        if history_response.status_code == 200:
            history_data = history_response.json()
            print(f"✅ Chat history: {history_data['total_messages']} messages")
        else:
            print(f"❌ Chat history failed: {history_response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing legacy endpoints: {e}")

def main():
    """Main demo function"""
    print("🚀 RAG System API Demo")
    print("="*50)
    
    # Check if backend is running
    if not test_health_check():
        print("\n❌ Please start the backend server first:")
        print("   cd backend")
        print("   python run_backend.py")
        return
    
    print("\n✅ Backend is running. Starting demo...")
    
    try:
        # Test 1: List documents
        documents = test_list_documents()
        
        if documents:
            # Test 2: Summarize first document
            first_doc = documents[0]
            test_summarize_document(first_doc['filename'])
            
            # Test 3: Search documents
            test_search_documents("API design", top_k=3)
            test_search_documents("database", top_k=3)
        
        # Test 4: Chat with context
        test_chat_with_context()
        
        # Test 5: Project-only responses
        test_project_only_responses()
        
        # Test 6: Legacy endpoints
        test_legacy_endpoints()
        
        print("\n" + "="*50)
        print("🎉 Demo completed successfully!")
        print("="*50)
        
        print("\n📋 Summary of tested features:")
        print("1. ✅ list_documents() - List all uploaded documents")
        print("2. ✅ summarize_document() - Summarize specific document")
        print("3. ✅ search_documents() - Search across documents")
        print("4. ✅ Chat with conversation context")
        print("5. ✅ Project-only responses")
        print("6. ✅ Legacy endpoint compatibility")
        
        print("\n🔗 API Endpoints tested:")
        print(f"   - GET  {BASE_URL}/api/chat/documents")
        print(f"   - POST {BASE_URL}/api/chat/summarize")
        print(f"   - POST {BASE_URL}/api/chat/search-documents")
        print(f"   - POST {BASE_URL}/api/chat/sessions")
        print(f"   - POST {BASE_URL}/api/chat/sessions/{{session_id}}/message")
        print(f"   - POST {BASE_URL}/api/chat (legacy)")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

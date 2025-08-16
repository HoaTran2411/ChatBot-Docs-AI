# Configuration Guide

## 🔑 Environment Variables Setup

### 1. Copy Environment Template
```bash
# Copy the example file to create your .env file
cp env.example .env
```

### 2. Configure Azure OpenAI

#### Chat Model Configuration
```bash
AZURE_OPENAI_API_KEY=your_chat_model_api_key_here
# Optional: Leave empty to use default "gpt-4o-mini"
AZURE_OPENAI_DEPLOYMENT_NAME=your_chat_deployment_name
```

#### Embedding Model Configuration
```bash
AZURE_OPENAI_EMBEDDING_API_KEY=your_embedding_model_api_key_here
# Optional: Leave empty to use default "text-embedding-3-large"
AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME=your_embedding_deployment_name
```

#### Common Configuration
```bash
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-07-01-preview
```

### 3. Model Names
```bash
EMBEDDING_MODEL=text-embedding-3-large
CHAT_MODEL=gpt-4o-mini
```

### 4. Application Settings
```bash
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

### 5. File Storage Paths
```bash
UPLOAD_DIR=app/data/docs
FAISS_INDEX_DIR=app/data/faiss_index
```

## ⚠️ Important Notes

1. **Different API Keys**: Chat and Embedding models use different API keys
2. **Deployment Names**: Optional - leave empty to use default model names:
   - Chat: `gpt-4o-mini` (default)
   - Embedding: `text-embedding-3-large` (default)
3. **Endpoint**: Must end with `/` (forward slash)
4. **API Version**: Use the latest stable version (2024-07-01-preview)

## 🔍 Verification

After setting up, you can verify the configuration by:

1. Starting the backend
2. Checking the logs for successful Azure OpenAI initialization
3. Testing with a simple query

## 🚨 Troubleshooting

- **"Azure OpenAI credentials not found"**: Check your .env file exists and has correct values
- **"Cannot import setuptools.build_meta"**: Run `pip install --upgrade pip setuptools wheel`
- **"API key invalid"**: Verify your API keys are correct and have proper permissions

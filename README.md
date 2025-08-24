# RBI Circular Chatbot

A PDF summarization chatbot for RBI circulars for NBFCs. The application uses natural language processing and RAG (Retrieval-Augmented Generation) to provide insights and answer questions about RBI circulars.

## Features

- **Web Scraping**: Automatically scrape RBI circulars from the official website
- **PDF Processing**: Extract and process text from PDF circulars
- **Vector Storage**: Store and retrieve document embeddings using ChromaDB
- **Team-specific Context**: Filter information based on team relevance (Risk, Credit, Operations, Treasury)
- **Chat Interface**: Ask questions about circulars and get instant answers
- **Summarization**: Get comprehensive summaries of circulars

## Architecture

The application consists of two main components:

1. **Backend API (FastAPI)**
   - PDF processing and text extraction
   - Vector storage and retrieval
   - LLM integration (Mistral AI)
   - RAG system for Q&A

2. **Frontend UI (Streamlit)**
   - Chat interface
   - Circular upload and management
   - Summary visualization

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Mistral AI API key (for LLM functionality)

### Running with Docker

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd RBI_chatbot
   ```

2. Create environment files:

   For backend (.env in the backend directory):
   ```
   MISTRAL_API_KEY=your_mistral_api_key
   ```

   For frontend (.env in the frontend directory):
   ```
   API_URL=http://backend:8000
   ```

3. Build and run the Docker containers:
   ```bash
   docker-compose up -d
   ```

4. Access the application:
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000/docs

### Running Locally

#### Backend

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create necessary directories:
   ```bash
   mkdir -p data/pdfs data/vectorstore data/tracking
   ```

4. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

#### Frontend

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

## Usage

1. **Upload Circulars**: Use the Upload tab to add RBI circulars in PDF format
2. **View Circulars**: See all processed circulars in the Circulars tab
3. **Read Summaries**: Get comprehensive summaries in the Latest Summary tab
4. **Ask Questions**: Use the Chat tab to ask questions about the circulars

## Project Structure

```
RBI_chatbot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── embeddings/
│   │   ├── llm/
│   │   ├── models/
│   │   ├── pdf/
│   │   ├── scraper/
│   │   └── tracking/
│   ├── data/
│   │   ├── pdfs/
│   │   ├── tracking/
│   │   └── vectorstore/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
└── docker-compose.yml
```

## Technologies Used

- **Backend**:
  - FastAPI
  - LangChain
  - ChromaDB
  - PyPDF2
  - Mistral AI
  - Sentence Transformers

- **Frontend**:
  - Streamlit
  - Pandas
  - Plotly

## Future Improvements

- Team-specific filtering for more relevant results
- User authentication and role-based access
- Scheduled scraping of new circulars
- Integration with email notifications
- Support for more document formats
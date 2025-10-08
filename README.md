# K-12 RAG Tutor

A comprehensive educational platform that combines Retrieval-Augmented Generation (RAG) with Groq's AI models to provide personalized tutoring and quiz generation for K-12 students. The application features a React frontend and a FastAPI backend with ChromaDB for vector storage.

## 🚀 Features

- **AI-Powered Tutoring**: Ask questions and get personalized answers based on grade level
- **Interactive Quiz Generation**: Create custom quizzes on various topics with different difficulty levels
- **Grade-Adaptive Content**: Content automatically adjusts to the student's grade level (K-12)
- **Mathematical Support**: Full LaTeX rendering for mathematical expressions
- **Vector Search**: Uses ChromaDB for efficient document retrieval
- **Modern UI**: Clean, responsive React interface with real-time feedback

## 🏗️ Architecture

- **Frontend**: React 19 with modern hooks and components
- **Backend**: FastAPI with async support
- **Database**: ChromaDB for vector storage and similarity search
- **AI Model**: Groq API for text generation
- **Embeddings**: Sentence Transformers for document embeddings

## 📋 Prerequisites

Before running this project, ensure you have the following installed:

- **Python 3.8+** (tested with Python 3.13.5)
- **Node.js 16+** (for React frontend)
- **npm** or **yarn** (package manager)
- **Git** (for cloning the repository)

## 🛠️ Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Gen_AI
```

### 2. Set Up Python Backend

#### Create and Activate Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

#### Install Python Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Install additional dependencies
pip install fastapi python-dotenv
```

#### Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file and add your GROQ API key
echo "GROQ_API_KEY=your_actual_groq_api_key_here" > .env
```

**Important**: You need to obtain a GROQ API key from [https://console.groq.com/](https://console.groq.com/) and replace `your_actual_groq_api_key_here` with your actual API key.

### 3. Set Up React Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Go back to project root
cd ..
```

### 4. Initialize the Database

The ChromaDB collection will be automatically created and populated when you first run the backend. This process may take a few minutes as it processes and embeds the educational content.

## 🚀 Running the Application

### Start the Backend Server

```bash
# Make sure you're in the project root and virtual environment is activated
source venv/bin/activate

# Start the FastAPI server
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000`

### Start the Frontend Development Server

Open a new terminal window and run:

```bash
# Navigate to frontend directory
cd frontend

# Start the React development server
npm start
```

The frontend will be available at `http://localhost:3000`

## 📖 Usage

### 1. Tutor Mode

- Select your grade level using the slider (1-12)
- Type your question in the input field
- Click "Ask" to get a personalized answer
- The AI will provide explanations appropriate for your grade level

### 2. Quiz Mode

- Choose a topic from the dropdown menu
- Select your grade level (1-12)
- Set the number of questions (3-15)
- Choose difficulty level (easy, medium, hard)
- Click "Start quiz" to generate questions
- Answer questions and check your responses
- Submit the quiz to see your score and explanations

## 🔧 API Endpoints

### Backend API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

#### Available Endpoints:

- `GET /` - Health check
- `POST /ask` - Ask a question to the tutor
- `POST /quiz/generate` - Generate quiz questions
- `POST /quiz/grade` - Grade quiz answers

#### Example API Usage:

```bash
# Health check
curl http://localhost:8000/

# Ask a question
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is photosynthesis?", "grade": 6}'

# Generate a quiz
curl -X POST "http://localhost:8000/quiz/generate" \
     -H "Content-Type: application/json" \
     -d '{"topic": "Algebra", "grade": 9, "num_questions": 5, "difficulty": "medium"}'
```

## 📁 Project Structure

```
Gen_AI/
├── backend/
│   └── main.py              # FastAPI application
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.js           # Main React component
│   │   ├── App.css          # Styling
│   │   └── index.js         # React entry point
│   └── package.json         # Frontend dependencies
├── data/
│   ├── test.jsonl           # Educational content dataset
│   └── test_without_grade1.jsonl
├── chroma_db/               # ChromaDB storage (auto-created)
├── scripts/
│   └── groq_evaluate.py     # Evaluation scripts
├── .env                     # Environment variables
├── .env.example            # Environment variables template
├── requirements.txt        # Python dependencies
├── package.json           # Root package.json
└── README.md              # This file
```

## 🧪 Testing

### Backend Testing

```bash
# Test the health endpoint
curl http://localhost:8000/

# Test with a sample question
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is 2+2?", "grade": 3}'
```

### Frontend Testing

The React app includes built-in testing capabilities:

```bash
cd frontend
npm test
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Your Groq API key | Yes |

### Backend Configuration

The backend can be configured by modifying the constants in `backend/main.py`:

- `GROQ_MODEL`: AI model to use (default: "openai/gpt-oss-20b")
- `EMBED_MODEL_NAME`: Embedding model (default: "all-MiniLM-L6-v2")
- `COLLECTION_NAME`: ChromaDB collection name (default: "k12_content")

## 🐛 Troubleshooting

### Common Issues

1. **Backend won't start**
   - Ensure Python virtual environment is activated
   - Check that all dependencies are installed
   - Verify GROQ_API_KEY is set correctly

2. **Frontend won't start**
   - Ensure Node.js is installed
   - Run `npm install` in the frontend directory
   - Check for port conflicts (3000, 8000)

3. **Database initialization fails**
   - Ensure you have write permissions in the project directory
   - Check available disk space
   - Verify the data files exist in the `data/` directory

4. **API calls fail**
   - Ensure backend is running on port 8000
   - Check CORS settings if accessing from different domain
   - Verify GROQ_API_KEY is valid and has sufficient credits

### Logs and Debugging

- Backend logs: Check the terminal where uvicorn is running
- Frontend logs: Check browser developer console
- Database logs: Check ChromaDB output during initialization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for providing the AI API
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [React](https://reactjs.org/) for the frontend framework
- [Sentence Transformers](https://www.sbert.net/) for embeddings

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Search existing issues in the repository
3. Create a new issue with detailed information about your problem

---

**Happy Learning! 🎓**

import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [grade, setGrade] = useState(6);

  const askQuestion = async () => {
    const response = await fetch("http://127.0.0.1:8000/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, grade })
    });
    const data = await response.json();
    setAnswer(data.answer || "No answer received.");
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>K-12 RAG Tutor</h1>

        <input
          type="text"
          placeholder="Ask a question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />

        <div>
          <label>Grade Level: {grade}</label>
          <input
            type="range"
            min="1"
            max="12"
            value={grade}
            onChange={(e) => setGrade(e.target.value)}
          />
        </div>

        <button onClick={askQuestion}>Ask</button>

        <div className="answer">
          <h2>Answer:</h2>
          <ReactMarkdown
            children={answer}
            remarkPlugins={[remarkMath]}
            rehypePlugins={[rehypeKatex]}
            components={{
              p: ({ node, ...props }) => (
                <p {...props} style={{ marginBottom: "1rem" }} />
              ),
            }}
          />
        </div>
      </header>
    </div>
  );
}

export default App;
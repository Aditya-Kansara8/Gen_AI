import React, { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css"; // for math formulas
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [grade, setGrade] = useState(5); // default grade 5
  const [answer, setAnswer] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post("http://127.0.0.1:8000/ask", {
        question,
        grade,
      });
      setAnswer(res.data.answer);
    } catch (err) {
      console.error(err);
      setAnswer("Error fetching answer.");
    }
  };

  return (
    <div className="App">
      <h1>K-12 RAG Tutor</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Grade: {grade}
          <input
            type="range"
            min="1"
            max="12"
            value={grade}
            onChange={(e) => setGrade(Number(e.target.value))} // ensure grade is a number
          />
        </label>
        <br />
        <label>
          Question:
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Type your question here..."
            style={{ width: "400px" }}
          />
        </label>
        <br />
        <button type="submit">Ask</button>
      </form>

      {answer && (
        <div className="answer">
          <ReactMarkdown
            children={answer}
            remarkPlugins={[remarkGfm]}
            rehypePlugins={[rehypeKatex]}
          />
        </div>
      )}
    </div>
  );
}

export default App;
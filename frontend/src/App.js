// frontend/src/App.js
import React, { useMemo, useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import "./App.css";

const topics = [
  "Arithmetic",
  "Fractions",
  "Algebra",
  "Geometry",
  "Word Problems",
  "SAT Foundations"
];

export default function App() {
  const [mode, setMode] = useState("tutor");

  // Tutor state
  const [tutorGrade, setTutorGrade] = useState(6);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  // Quiz state
  const [topic, setTopic] = useState("SAT Foundations");
  const [grade, setGrade] = useState(9);
  const [numQuestions, setNumQuestions] = useState(5);
  const [difficulty, setDifficulty] = useState("medium");
  const [quiz, setQuiz] = useState(null); // { items: [...], meta: {...} }
  const [idx, setIdx] = useState(0);
  const [selected, setSelected] = useState({}); // id -> "A"/"B"/"C"/"D"
  const [checkedSet, setCheckedSet] = useState({}); // id -> boolean
  const [grading, setGrading] = useState(null); // grading response

  // ----- Tutor -----
  const askTutor = async (e) => {
    e.preventDefault();
    setAnswer("Thinking…");
    try {
      const res = await axios.post("http://127.0.0.1:8000/ask", {
        question,
        grade: tutorGrade
      });
      setAnswer(res.data.answer || "No answer.");
    } catch (err) {
      console.error(err);
      setAnswer("Error fetching answer.");
    }
  };

  // ----- Quiz: generate -----
  const startQuiz = async () => {
    setQuiz(null);
    setIdx(0);
    setSelected({});
    setCheckedSet({});
    setGrading(null);
    const res = await axios.post("http://127.0.0.1:8000/quiz/generate", {
      topic,
      grade,
      num_questions: numQuestions,
      difficulty
    });
    setQuiz(res.data);
  };

  const current = useMemo(() => {
    if (!quiz || !quiz.items || quiz.items.length === 0) return null;
    return quiz.items[idx];
  }, [quiz, idx]);

  const choose = (qid, letter) => {
    setSelected((prev) => ({ ...prev, [qid]: letter }));
  };

  const onCheck = () => {
    if (!current) return;
    setCheckedSet((p) => ({ ...p, [current.id]: true }));
  };

  const next = () => {
    if (!quiz) return;
    setIdx((i) => Math.min(i + 1, quiz.items.length - 1));
  };

  const prev = () => {
    if (!quiz) return;
    setIdx((i) => Math.max(i - 1, 0));
  };

  const skip = () => next();

  const submitQuiz = async () => {
    if (!quiz) return;
    const answers = Object.keys(selected).map((id) => ({
      id,
      selected: selected[id]
    }));
    const res = await axios.post("http://127.0.0.1:8000/quiz/grade", {
      items: quiz.items,
      answers
    });
    setGrading(res.data);
  };

  // ----- Renderers -----
  const renderMarkdown = (md) => {
    if (!md) return "";
    
    // Pre-process the markdown to ensure math expressions are properly formatted
    let processedMd = md;
    
    // Handle standalone math expressions that might not be wrapped in $ or $$
    // This is a fallback for expressions that the backend might have missed
    const mathPatterns = [
      /\\frac\{[^}]+\}\{[^}]+\}/g,  // fractions
      /\\sqrt\{[^}]+\}/g,           // square roots
      /\\[a-zA-Z]+\{[^}]*\}/g,      // other LaTeX commands with braces
      /\\[a-zA-Z]+/g,               // simple LaTeX commands
    ];
    
    mathPatterns.forEach(pattern => {
      processedMd = processedMd.replace(pattern, (match) => {
        // Only wrap if not already wrapped in $ or $$
        if (!match.startsWith('$') && !match.startsWith('$$')) {
          return `$${match}$`;
        }
        return match;
      });
    });
    
    return (
      <ReactMarkdown 
        remarkPlugins={[remarkMath]} 
        rehypePlugins={[rehypeKatex]}
        components={{
          // Custom component for better math rendering
          p: ({ children }) => <p className="math-inline">{children}</p>
        }}
      >
        {processedMd}
      </ReactMarkdown>
    );
  };

  const ProgressDots = ({ total, active }) => (
    <div className="qa-progress">
      {Array.from({ length: total }).map((_, i) => (
        <span key={i} className={`dot ${i === active ? "active" : ""}`} />
      ))}
    </div>
  );

  return (
    <div className="App">
      <header className="topbar">
        <div className="brand">K-12 RAG Tutor</div>
        <nav className="tabs">
          <button
            className={mode === "tutor" ? "tab active" : "tab"}
            onClick={() => setMode("tutor")}
          >
            Tutor
          </button>
          <button
            className={mode === "quiz" ? "tab active" : "tab"}
            onClick={() => setMode("quiz")}
          >
            Quiz
          </button>
        </nav>
      </header>

      {mode === "tutor" && (
        <main className="tutor-wrap">
          <form onSubmit={askTutor} className="tutor-form">
            <div className="row">
              <label>Grade: {tutorGrade}</label>
              <input
                type="range"
                min="1"
                max="12"
                value={tutorGrade}
                onChange={(e) => setTutorGrade(parseInt(e.target.value))}
              />
            </div>
            <div className="row">
              <input
                type="text"
                placeholder="Ask a question…"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
              />
            </div>
            <button type="submit" className="primary">Ask</button>
          </form>

          {answer && (
            <div className="answer">
              <h2>Answer</h2>
              {renderMarkdown(answer)}
            </div>
          )}
        </main>
      )}

      {mode === "quiz" && (
        <main className="quiz-shell">
          {/* Left nav / course rail */}
          <aside className="quiz-rail">
            <div className="crumbs">COURSE: {topic} &gt; Quiz</div>
            <div className="quiz-card">
              <div className="quiz-title">Quiz</div>
              <div className="quiz-sub">K-12 • {difficulty} • {numQuestions} questions</div>
            </div>

            <div className="setup">
              <div className="group">
                <label>Topic</label>
                <select value={topic} onChange={(e) => setTopic(e.target.value)}>
                  {topics.map((t) => (
                    <option key={t} value={t}>{t}</option>
                  ))}
                </select>
              </div>

              <div className="group">
                <label>Grade: {grade}</label>
                <input
                  type="range"
                  min="1"
                  max="12"
                  value={grade}
                  onChange={(e) => setGrade(parseInt(e.target.value))}
                />
              </div>

              <div className="group">
                <label>Questions</label>
                <input
                  type="number"
                  min="3"
                  max="15"
                  value={numQuestions}
                  onChange={(e) => setNumQuestions(parseInt(e.target.value || "5"))}
                />
              </div>

              <div className="group">
                <label>Difficulty</label>
                <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                  <option value="easy">easy</option>
                  <option value="medium">medium</option>
                  <option value="hard">hard</option>
                </select>
              </div>

              <button onClick={startQuiz} className="primary">Start quiz</button>
            </div>
          </aside>

          {/* Main panel */}
          <section className="quiz-pane">
            {!quiz && (
              <div className="splash">
                <div className="big">Time for a quiz?</div>
                <div className="sub">Get ready for questions on the unit so far.</div>
                <div className="meta">{numQuestions} questions • 5–10 minutes</div>
              </div>
            )}

            {quiz && current && (
              <div className="q-card">
                <div className="q-header">
                  <div className="q-count">
                    Question {idx + 1} of {quiz.items.length}
                  </div>
                  <ProgressDots total={quiz.items.length} active={idx} />
                </div>

                <div className="q-body">
                  <div className="q-text">
                    {renderMarkdown(current.question_md)}
                  </div>

                  <div className="choices">
                    {["A","B","C","D"].map((k) => (
                      <label key={k} className={`choice ${selected[current.id] === k ? "selected" : ""}`}>
                        <input
                          type="radio"
                          name={`q-${current.id}`}
                          checked={selected[current.id] === k}
                          onChange={() => choose(current.id, k)}
                        />
                        <span className="letter">{k}</span>
                        <span className="text">{current.choices?.[k] || ""}</span>
                      </label>
                    ))}
                  </div>

                  <div className="q-actions">
                    <button 
                      onClick={prev} 
                      disabled={idx === 0}
                      className="primary"
                    >
                      &larr; Previous
                    </button>
                    <button onClick={skip} className="linkish">Skip</button>
                   
                    <button 
                      onClick={next} 
                      disabled={idx === quiz.items.length - 1}
                      className="primary"
                    >
                      Next &rarr;
                    </button>
                  </div>

                  {checkedSet[current.id] && (
                    <div className="explain">
                      <div className="badge">
                        {selected[current.id] === current.correct ? "Correct ✅" : `Answer: ${current.correct}`}
                      </div>
                      <div className="exp-body">
                        {renderMarkdown(current.explanation_md)}
                      </div>
                    </div>
                  )}
                </div>

                {idx === quiz.items.length - 1 && (
                  <div className="submit-row">
                    <button onClick={submitQuiz} className="primary">Submit Quiz</button>
                  </div>
                )}
              </div>
            )}

            {grading && (
              <div className="results">
                <div className="score">
                  Score: {grading.score} / {grading.total}
                </div>
                <div className="result-list">
                  {grading.results.map((r, i) => (
                    <div key={r.id} className={`result-item ${r.is_correct ? "ok" : "bad"}`}>
                      <div className="r-head">
                        Q{i+1}: {r.is_correct ? "Correct" : `Incorrect (correct: ${r.correct})`}
                      </div>
                      <div className="r-exp">
                        {renderMarkdown(r.explanation_md)}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </section>
        </main>
      )}
    </div>
  );
}
import { useState } from "react";
import "./App.css";
import api from "./api";

function App() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [reply, setReply] = useState("");
  const [results, setResults] = useState([]);

  const recommend = async () => {
    if (!query.trim()) {
      alert("Please enter a hiring requirement.");
      return;
    }

    setLoading(true);
    setReply("");
    setResults([]);

    try {
      const { data } = await api.post("/chat", {
        messages: [
          {
            role: "user",
            content: query,
          },
        ],
      });

      console.log("Backend Response:", data);

      if (data.success) {
        setReply(data.reply);
        setResults(data.recommendations);
      } else {
        setReply(data.reply || "No recommendations found.");
      }
    } catch (error) {
      console.error("API Error:", error);

      if (error.response) {
        console.log(error.response.data);

        setReply(
          error.response.data.reply ||
            error.response.data.detail ||
            "Backend returned an error."
        );
      } else {
        setReply("Unable to connect to backend.");
      }
    }

    setLoading(false);
  };

  return (
    <div className="container">

      <h1>SHL Assessment Recommender</h1>

      <p className="subtitle">
        Find the best SHL assessments using AI
      </p>

      <textarea
        rows={4}
        placeholder="Example: I want to hire a Python backend developer."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />

      <button onClick={recommend} disabled={loading}>
        {loading ? "Finding Assessments..." : "Recommend"}
      </button>

      {reply && (
        <div className="reply">
          <h2>AI Recommendation</h2>

          <pre
            style={{
              whiteSpace: "pre-wrap",
              fontFamily: "inherit",
            }}
          >
            {reply}
          </pre>
        </div>
      )}

      {results.length > 0 && (
        <>
          <h2>Recommended Assessments</h2>

          {results.map((assessment) => (
            <div
              className="card"
              key={assessment.entity_id}
            >
              <h3>{assessment.name}</h3>

              <p>{assessment.description}</p>

              <div className="details">

                <p>
                  <strong>Duration:</strong>{" "}
                  {assessment.duration}
                </p>

                <p>
                  <strong>Remote:</strong>{" "}
                  {assessment.remote}
                </p>

                <p>
                  <strong>Adaptive:</strong>{" "}
                  {assessment.adaptive}
                </p>

                <p>
                  <strong>Job Levels:</strong>{" "}
                  {assessment.job_levels?.join(", ")}
                </p>

                <p>
                  <strong>Languages:</strong>{" "}
                  {assessment.languages?.join(", ")}
                </p>

              </div>

              <a
                href={assessment.link}
                target="_blank"
                rel="noopener noreferrer"
              >
                Open Assessment
              </a>

            </div>
          ))}
        </>
      )}

    </div>
  );
}

export default App;
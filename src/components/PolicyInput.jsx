import React, { useState } from "react";
import { Upload, MessageSquare, Sparkles } from "lucide-react";
import "./PolicyInput.css";

const PolicyInput = () => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState(null);

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files).slice(0, 5); // limit to 5 files
    setUploadedFiles(files);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (uploadedFiles.length === 0) {
      alert("Please upload at least one PDF.");
      return;
    }

    // Upload PDFs first
    const formData = new FormData();
    uploadedFiles.forEach((file) => formData.append("files", file));

    try {
      const uploadRes = await fetch("http://localhost:8000/upload_docs", {
        method: "POST",
        body: formData,
      });
      const uploadData = await uploadRes.json();
      if (!uploadRes.ok) {
        alert(uploadData.error || "Document upload failed.");
        return;
      }
      console.log("✅ Upload success:", uploadData.message);
    } catch (err) {
      console.error("❌ Upload error:", err);
      alert("Failed to upload documents.");
      return;
    }

    // Analyze query after upload
    if (query.trim()) {
      setLoading(true);
      setAnswer(null);

      try {
        const response = await fetch("http://localhost:8000/analyse_query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: query }), // must match backend
        });

        const data = await response.json();

        if (!response.ok) {
          alert(data.error || "Analysis failed.");
          setAnswer(null);
          return;
        }

        setAnswer({
          extracted_information:
            data.Extracted_Information || "Server error or connection failed.",
        });
      } catch (error) {
        console.error("❌ Analysis error:", error);
        alert("Failed to analyze query. Please try again.");
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <form className="policy-input-card" onSubmit={handleSubmit}>
      {/* File Upload */}
      <div className="input-group">
        <label className="input-label">
          <Upload className="input-icon" size={18} />
          Upload PDF Documents (max 5)
        </label>
        <input
          type="file"
          className="styled-file"
          onChange={handleFileChange}
          multiple
          accept="application/pdf"
        />
      </div>

      {/* Query Box */}
      <div className="input-group">
        <label className="input-label">
          <MessageSquare className="input-icon" size={18} />
          Ask a Query
        </label>
        <textarea
          placeholder="Type your question about the policies..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="styled-textarea"
        />
      </div>

      {/* Submit Button */}
      <button type="submit" className="submit-btn" disabled={loading}>
        <Sparkles size={18} className="sparkles-icon" />
        {loading ? "Analyzing..." : "Analyze Query"}
      </button>

      {/* Answer Output */}
      {answer && (
        <div
          className="assistant-response"
          style={{
            backgroundColor: "#FFF3CD",
            padding: "1rem",
            borderRadius: "6px",
            marginTop: "1rem",
          }}
        >
          <strong>
            <h3>Assistant Response</h3>
          </strong>
          <p>
            <strong>Extracted Information:</strong>{" "}
            {answer.extracted_information || "No extracted information."}
          </p>
        </div>
      )}
    </form>
  );
};

export default PolicyInput;

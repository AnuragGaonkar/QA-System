import React, { useState } from 'react';
import { FileText, CheckCircle } from 'lucide-react';
import PolicyInput from './components/PolicyInput';
import ResultsPanel from './components/ResultsPanel';
import './App.css';

const App = () => {
  const [results, setResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  // Handle form submission from PolicyInput
  const handlePolicySubmit = async ({ selectedMinistry, uploadedFile, query }) => {
    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append("ministry", selectedMinistry);
      if (uploadedFile) formData.append("file", uploadedFile);
      if (query) formData.append("query", query);

      const res = await fetch('http://localhost:8000/process-policy', {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();
      setResults(data);
    } catch (error) {
      console.error("❌ Error processing policy:", error);
      setResults({
        info: "Server error or connection failed.",
        sentiment: "",
        feedback: "",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <div className="container">
        {/* Header */}
        <div className="header">
          <div className="header-icon">
            <FileText className="header-icon-svg" />
          </div>
          <h1 className="title">Smart Research Assistant</h1>
          <p className="subtitle">
            Upload a research papers, ask questions, and receive summarised answers for better insights.
          </p>
        </div>

        {/* Main Content */}
        <div className="main-content">
          <PolicyInput onSubmit={handlePolicySubmit} />

          {/* Response Section */}
          {(results || isLoading) && (
            <div className="response-section">
              <div className="response-header">
                <div className="response-icon">
                  {isLoading ? (
                    <div className="loading-spinner"></div>
                  ) : (
                    <CheckCircle className="response-icon-svg" />
                  )}
                </div>
                <h3 className="response-title">
                  {isLoading ? 'Processing...' : 'Assistant Response'}
                </h3>
              </div>

              {isLoading ? (
                <div className="loading-content">
                  <div className="loading-spinner small"></div>
                  <span>Analyzing your query...</span>
                </div>
              ) : (
                <>
                  <ResultsPanel results={results} />
              
                </>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="footer">
          <p>Powered by AI • Secure & Private • Real-time Analysis</p>
        </div>
      </div>
    </div>
  );
};

export default App;

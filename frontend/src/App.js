import React, { useState } from 'react';
import './App.css';

function App() {
  const [prompt, setPrompt] = useState("");
  const [itinerary, setItinerary] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setItinerary("");

    try {
      const response = await fetch("http://localhost:8000/generate-itinerary", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ prompt: prompt }),
      });

      // --- START OF CORRECTED CODE ---
      if (!response.ok) {
        // Handle server errors (like 500)
        throw new Error(`Server error: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();

      if (data.itinerary) {
        setItinerary(data.itinerary);
      } else if (data.error) {
        // Handle expected errors from our backend
        // This is the corrected line:
        setItinerary("Error: " + data.error); 
      } else {
        // Handle unexpected responses
        setItinerary("Error: Received an invalid response from the server.");
      }
      // --- END OF CORRECTED CODE ---

    } catch (error) {
      // This will catch the "throw new Error" from above
      setItinerary(error.toString());
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>GenAI Itinerary Planner ✈️</h1>
        <form onSubmit={handleSubmit}>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="e.g., Plan a 3-day trip to Paris"
            rows="3"
            cols="50"
          />
          <br />
          <button type="submit" disabled={isLoading}>
            {isLoading ? "Generating..." : "Generate Itinerary"}
          </button>
        </form>
        <div className="itinerary-output">
          <pre>{itinerary}</pre>
        </div>
      </header>
    </div>
  );
}

export default App;
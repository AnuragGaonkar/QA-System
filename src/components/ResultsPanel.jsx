export default function ResultsPanel({ results }) {
  return (
    <div className="mt-6 p-6 bg-white border border-gray-200 rounded-lg shadow-md space-y-4">
      <h2 className="text-xl font-bold text-gray-800">Policy Analysis</h2>

      <div className="bg-gray-50 p-4 rounded-md space-y-2">
        <p>
          <strong>Extracted Information:</strong> {results.info || "No info available."}
        </p>
       
      </div>
    </div>
  );
}

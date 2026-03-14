import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Legend, ResponsiveContainer } from 'recharts';

function App() {
  const [kpis, setKpis] = useState({});
  const [trend, setTrend] = useState([]);
  const [recommendation, setRecommendation] = useState('');

  useEffect(() => {
    fetch('/demo_report.json')
      .then(response => response.json())
      .then(data => {
        setKpis(data.kpis);
        setTrend(data.charts[0].data);
        setRecommendation(data.recommendation);
      })
      .catch(error => console.error('Error fetching data:', error));
  }, []);

  return (
    <div className="min-h-screen bg-gray-100 p-8 print:bg-white print:p-4">
      {/* Report Header */}
      <div className="mb-8 text-center print:text-left">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">Procurement Analytics Report</h1>
        <h2 className="text-2xl text-gray-700 mb-4">Purchase Quantity Trend Analysis</h2>
        <div className="text-sm text-gray-600">
          <p>Generated On: {new Date().toLocaleDateString()}</p>
          <p>Item: Cement (50kg)</p>
        </div>
      </div>

      {/* Header Section */}
      <header className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-800">Procurement Analytics Report</h1>
          <p className="text-lg text-gray-600">Purchase Quantity Trend Dashboard</p>
        </div>
        <button 
          className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded print:hidden"
          onClick={() => window.location.href = "/download-report"}
        >
          Download Report
        </button>
      </header>

      {/* KPI Cards Section */}
      <section className="mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Key Performance Indicators</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <div className="bg-white p-4 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Total Purchase Quantity</h3>
            <p className="text-2xl font-bold text-gray-800">{kpis.total_purchase_qty || 48000}</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Total Issued Quantity</h3>
            <p className="text-2xl font-bold text-gray-800">41200</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Current Stock</h3>
            <p className="text-2xl font-bold text-gray-800">{kpis.current_stock || 6800}</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Lowest Stock</h3>
            <p className="text-2xl font-bold text-gray-800">520</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-md">
            <h3 className="text-sm font-medium text-gray-500">Highest Stock</h3>
            <p className="text-2xl font-bold text-gray-800">9200</p>
          </div>
        </div>
      </section>

      {/* Chart Section */}
      <section className="mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Purchase Trend Analysis</h2>
        <div className="bg-white p-8 rounded-lg shadow-md">
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={trend} isAnimationActive={false}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Legend />
              <Line type="monotone" dataKey="total_purchase_qty" stroke="#8884d8" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      {/* Recommendation Section */}
      <section>
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Recommendation</h2>
        <div className="bg-gray-50 p-6 rounded-lg border-l-4 border-blue-500">
          <p className="text-gray-700">{recommendation || "Anticipate increasing demand and adjust procurement plans accordingly."}</p>
        </div>
      </section>
    </div>
  );
}

export default App;
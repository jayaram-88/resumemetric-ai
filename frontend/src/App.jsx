import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setError('');
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a candidate resume PDF first.');
      return;
    }

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    setResults(null);
    setError('');

    try {
      const response = await axios.post('http://127.0.0.1:8000/api/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResults(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred during candidate ingestion.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ fontFamily: '"Segoe UI", Roboto, Helvetica, Arial, sans-serif', maxWidth: '1000px', margin: '40px auto', padding: '0 20px', color: '#202124' }}>
      <h1 style={{ textAlign: 'center', color: '#1a73e8', marginBottom: '5px', fontWeight: '600' }}>ResumeMetric AI Engine</h1>
      <p style={{ textAlign: 'center', color: '#5f6368', margin: '0 0 30px 0', fontSize: '16px' }}>Automated Candidate Screening & Evaluation Portal</p>
      
      {/* File Ingestion Area */}
      <form onSubmit={handleUpload} style={{ border: '2px dashed #1a73e8', padding: '40px 20px', textAlign: 'center', borderRadius: '8px', marginBottom: '35px', backgroundColor: '#f8f9fa' }}>
        <input type="file" accept=".pdf" onChange={handleFileChange} style={{ marginBottom: '20px', fontSize: '15px' }} />
        <br />
        <button type="submit" disabled={loading} style={{ backgroundColor: '#1a73e8', color: 'white', border: 'none', padding: '12px 28px', borderRadius: '4px', fontSize: '16px', fontWeight: 'bold', cursor: 'pointer', boxShadow: '0 1px 3px rgba(0,0,0,0.15)' }}>
          {loading ? 'Processing Profile Engine...' : 'Evaluate Candidate Resume'}
        </button>
      </form>

      {error && <div style={{ color: '#c5221f', backgroundColor: '#fce8e6', padding: '12px', borderRadius: '4px', textAlign: 'center', fontWeight: 'bold', marginBottom: '20px', border: '1px solid #fad2cf' }}>{error}</div>}

      {/* Corporate Evaluation Intelligence Dashboard */}
      {results && (
        <div style={{ border: '1px solid #dadce0', borderRadius: '8px', backgroundColor: '#fff', boxShadow: '0 4px 16px rgba(0,0,0,0.08)', overflow: 'hidden' }}>
          
          {/* Header Metric Overview Bar */}
          <div style={{ backgroundColor: '#f8f9fa', padding: '24px', borderBottom: '1px solid #dadce0', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '20px' }}>
            <div style={{ flex: 1 }}>
              <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#5f6368', fontWeight: '700', display: 'block', letterSpacing: '0.8px', marginBottom: '4px' }}>Primary Role Prediction</span>
              <strong style={{ fontSize: '24px', color: '#1a73e8', fontWeight: '600' }}>{results.primary_role_prediction}</strong>
            </div>
            <div style={{ textAlign: 'right', minWidth: '150px' }}>
              <span style={{ fontSize: '11px', textTransform: 'uppercase', color: '#5f6368', fontWeight: '700', display: 'block', letterSpacing: '0.8px', marginBottom: '4px' }}>Recruiter Confidence Index</span>
              <strong style={{ fontSize: '32px', fontWeight: '700', color: results.recruiter_confidence_score >= 75 ? '#137333' : results.recruiter_confidence_score >= 50 ? '#b06000' : '#c5221f' }}>{results.recruiter_confidence_score}%</strong>
            </div>
          </div>

          <div style={{ padding: '28px' }}>
            {/* System Automated Action Recommendation Banner */}
            <div style={{ backgroundColor: results.recruiter_confidence_score >= 75 ? '#e6f4ea' : results.recruiter_confidence_score >= 50 ? '#fef7e0' : '#fce8e6', padding: '16px', borderRadius: '6px', borderLeft: '6px solid', borderColor: results.recruiter_confidence_score >= 75 ? '#137333' : results.recruiter_confidence_score >= 50 ? '#b06000' : '#c5221f', marginBottom: '30px' }}>
              <h4 style={{ margin: '0 0 6px 0', textTransform: 'uppercase', fontSize: '11px', color: '#202124', letterSpacing: '0.5px', fontWeight: '700' }}>Automated Operational Guidance</h4>
              <p style={{ margin: 0, fontWeight: '600', fontSize: '15.5px', color: '#202124' }}>{results.hiring_recommendation}</p>
            </div>

            {/* Pipeline Distribution Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '30px' }}>
              {/* Alternative Pipeline Match Rates */}
              <div style={{ border: '1px solid #e8eaed', borderRadius: '6px', padding: '18px', backgroundColor: '#fff' }}>
                <h3 style={{ fontSize: '16px', color: '#1a73e8', borderBottom: '2px solid #e8eaed', paddingBottom: '8px', marginTop: 0, fontWeight: '600' }}>Alternative Role Match Rates</h3>
                <ul style={{ paddingLeft: '0', listStyleType: 'none', margin: '12px 0 0 0' }}>
                  {results.alternative_roles.map((role, idx) => (
                    <li key={idx} style={{ marginBottom: '10px', padding: '8px 12px', backgroundColor: '#f1f3f4', borderRadius: '4px', fontSize: '14.5px', fontWeight: '500', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span>{role.split(' (')[0]}</span>
                      <strong style={{ color: '#5f6368' }}>{role.substring(role.indexOf('('))}</strong>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Core Skill Missing Gaps Card */}
              <div style={{ border: '1px solid #f9dad6', borderRadius: '6px', padding: '18px', backgroundColor: '#fdf7f7' }}>
                <h3 style={{ fontSize: '16px', color: '#d93025', borderBottom: '2px solid #fad2cf', paddingBottom: '8px', marginTop: 0, fontWeight: '600' }}>Identified Skill Gaps Matrix</h3>
                <ul style={{ paddingLeft: '20px', margin: '12px 0 0 0', color: '#202124', fontSize: '14.5px', lineHeight: '1.5' }}>
                  {results.skill_gaps.map((gap, idx) => (
                    <li key={idx} style={{ marginBottom: '8px' }}>{gap}</li>
                  ))}
                </ul>
              </div>
            </div>

          </div>
        </div>
      )}
    </div>
  );
}

export default App;
import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import ThemeToggle from '../components/ThemeToggle';
import RulesChecked from '../components/RulesChecked';
import '../styles/Report.css';

const Report = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { analyses } = location.state || {};
  const [expandedFile, setExpandedFile] = useState(null);
  const [showAllRecs, setShowAllRecs] = useState(false);

  // Reset showAllRecs when switching files
  useEffect(() => {
    setShowAllRecs(false);
  }, [expandedFile]);

  if (!analyses || analyses.length === 0) {
    return (
      <div className="container">
        <ThemeToggle />
        <div style={{ textAlign: 'center', padding: '50px' }}>
          <h2>No Report Data Available</h2>
          <button onClick={() => navigate('/')} className="nav-button">
            <i className="fas fa-arrow-left"></i> Back to Home
          </button>
        </div>
      </div>
    );
  }

  // Calculate overall statistics
  const totalFiles = analyses.length;

  const toggleFile = (index) => {
    setExpandedFile(expandedFile === index ? null : index);
  };

  return (
    <div>
      <ThemeToggle />
      
      <div className="report-container">
        {/* Header */}
        <div className="report-header">
          <button onClick={() => navigate('/')} className="back-button">
            <i className="fas fa-arrow-left"></i> Back
          </button>
          <h1><i className="fas fa-file-alt"></i> Configuration Analysis Report</h1>
          <p className="report-subtitle">{totalFiles} file(s) analyzed</p>
        </div>


        {/* Individual File Summaries */}
        <div className="files-section">
          <h2 className="section-title">
            <i className="fas fa-folder-open"></i> Individual File Summaries
          </h2>
          
          <div className="files-layout">
            {/* Left Sidebar - File Names */}
            <div className="files-sidebar">
              {analyses.map((analysis, index) => (
                <div
                  key={index}
                  className={`file-name-item ${expandedFile === index ? 'active' : ''}`}
                  onClick={() => toggleFile(index)}
                >
                  <i className="fas fa-file-code"></i>
                  <div className="file-name-content">
                    <div className="file-name-text">{analysis.filename || analysis.file_name}</div>
                    <div className="file-config-type-small">
                      {analysis.config_description || analysis.config_type || 'Unknown Configuration'}
                    </div>
                  </div>
                  {expandedFile === index && (
                    <i className="fas fa-chevron-right active-indicator"></i>
                  )}
                </div>
              ))}
            </div>

            {/* Middle/Right Panel - File Details */}
            <div className="files-details-panel">
              {expandedFile !== null ? (
                <div className="file-summary-details">
                  <div className="details-header">
                    <h3 className="details-file-name">
                      <i className="fas fa-file-code"></i> {analyses[expandedFile].filename || analyses[expandedFile].file_name}
                    </h3>
                    <p className="details-config-type">
                      {analyses[expandedFile].config_description || analyses[expandedFile].config_type || 'Unknown Configuration'}
                    </p>
                  </div>

                  {/* Rules Checked */}
                  {analyses[expandedFile].rules_checked && analyses[expandedFile].rules_checked.length > 0 && (
                    <div className="details-section">
                      <RulesChecked rulesChecked={analyses[expandedFile].rules_checked} />
                    </div>
                  )}

                  {/* Recommendations */}
                  {analyses[expandedFile].recommendations && analyses[expandedFile].recommendations.length > 0 && (
                    <div className="details-section">
                      <h4 className="details-title">
                        <i className="fas fa-lightbulb"></i> Recommendations
                        {analyses[expandedFile].recommendations.length > 3 && (
                          <span style={{ fontSize: '0.8em', color: 'var(--text-secondary)', marginLeft: '8px' }}>
                            ({analyses[expandedFile].recommendations.length} total)
                          </span>
                        )}
                      </h4>
                      <ul className="recommendations-list">
                        {(showAllRecs 
                          ? analyses[expandedFile].recommendations 
                          : analyses[expandedFile].recommendations.slice(0, 3)
                        ).map((rec, recIndex) => (
                          <li key={recIndex}>{rec}</li>
                        ))}
                      </ul>
                      {analyses[expandedFile].recommendations.length > 3 && (
                        <button 
                          onClick={() => setShowAllRecs(!showAllRecs)}
                          style={{
                            marginTop: '10px',
                            padding: '8px 16px',
                            background: 'var(--accent-primary)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '6px',
                            cursor: 'pointer',
                            fontSize: '0.9em',
                            fontWeight: '600',
                            transition: 'all 0.2s'
                          }}
                          onMouseOver={(e) => e.target.style.opacity = '0.9'}
                          onMouseOut={(e) => e.target.style.opacity = '1'}
                        >
                          <i className={`fas fa-chevron-${showAllRecs ? 'up' : 'down'}`} style={{ marginRight: '6px' }}></i>
                          {showAllRecs ? 'Show Less' : `Show ${analyses[expandedFile].recommendations.length - 3} More`}
                        </button>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <div className="no-file-selected">
                  <i className="fas fa-hand-pointer"></i>
                  <p>Select a file from the left to view its details</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Footer Actions */}
        <div className="report-footer">
          <button onClick={() => navigate('/')} className="action-button primary">
            <i className="fas fa-upload"></i> Analyze Another File
          </button>
        </div>
      </div>
    </div>
  );
};

export default Report;


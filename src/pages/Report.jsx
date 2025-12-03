import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import ThemeToggle from '../components/ThemeToggle';
import RulesChecked from '../components/RulesChecked';
import '../styles/Report.css';

const Report = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { analyses } = location.state || {};
  const [expandedFile, setExpandedFile] = useState(null);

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
  const totalIssues = analyses.reduce((sum, a) => sum + (a.summary?.total_issues || 0), 0);
  const totalHigh = analyses.reduce((sum, a) => sum + (a.summary?.high_severity || 0), 0);
  const totalMedium = analyses.reduce((sum, a) => sum + (a.summary?.medium_severity || 0), 0);
  const totalLow = analyses.reduce((sum, a) => sum + (a.summary?.low_severity || 0), 0);

  // Calculate overall rules statistics
  let totalRulesPassed = 0;
  let totalRulesFailed = 0;
  let totalRulesNA = 0;
  let totalRulesCount = 0;

  analyses.forEach(analysis => {
    if (analysis.rules_checked) {
      analysis.rules_checked.forEach(rule => {
        totalRulesCount++;
        if (rule.status === 'passed') totalRulesPassed++;
        else if (rule.status === 'failed') totalRulesFailed++;
        else if (rule.status === 'not_applicable') totalRulesNA++;
      });
    }
  });

  const overallPassRate = totalRulesCount > 0 ? Math.round((totalRulesPassed / totalRulesCount) * 100) : 0;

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

        {/* Overall Analysis Summary */}
        <div className="summary-section">
          <h2 className="section-title">
            <i className="fas fa-chart-line"></i> Overall Analysis Summary
          </h2>
          
          <div className="summary-grid">
            <div className="summary-card">
              <div className="summary-label">Files Analyzed</div>
              <div className="summary-value">{totalFiles}</div>
            </div>
            
            <div className="summary-card">
              <div className="summary-label">Total Issues</div>
              <div className="summary-value">{totalIssues}</div>
            </div>
            
            <div className="summary-card severity-high">
              <div className="summary-label">High Severity</div>
              <div className="summary-value">{totalHigh}</div>
            </div>
            
            <div className="summary-card severity-medium">
              <div className="summary-label">Medium Severity</div>
              <div className="summary-value">{totalMedium}</div>
            </div>
            
            <div className="summary-card severity-low">
              <div className="summary-label">Low Severity</div>
              <div className="summary-value">{totalLow}</div>
            </div>
            
            <div className="summary-card compliance">
              <div className="summary-label">Rules Compliance</div>
              <div className="summary-value">{overallPassRate}%</div>
              <div className="summary-subtitle">{totalRulesPassed} passed / {totalRulesFailed} failed</div>
            </div>
          </div>
        </div>

        {/* Individual File Summaries */}
        <div className="files-section">
          <h2 className="section-title">
            <i className="fas fa-folder-open"></i> Individual File Summaries
          </h2>
          
          {analyses.map((analysis, index) => (
            <div key={index} className="file-summary-card">
              <div className="file-summary-header" onClick={() => toggleFile(index)}>
                <div className="file-summary-info">
                  <h3 className="file-name">
                    <i className="fas fa-file-code"></i> {analysis.filename || analysis.file_name}
                  </h3>
                  <p className="file-config-type">
                    {analysis.config_description || analysis.config_type || 'Unknown Configuration'}
                  </p>
                </div>
                
                <div className="file-summary-stats">
                  <i className={`fas fa-chevron-${expandedFile === index ? 'up' : 'down'} expand-icon`}></i>
                </div>
              </div>

              {expandedFile === index && (
                <div className="file-summary-details">
                  {/* Rules Checked */}
                  {analysis.rules_checked && analysis.rules_checked.length > 0 && (
                    <div className="details-section">
                      <RulesChecked rulesChecked={analysis.rules_checked} />
                    </div>
                  )}

                  {/* Recommendations */}
                  {analysis.recommendations && analysis.recommendations.length > 0 && (
                    <div className="details-section">
                      <h4 className="details-title">
                        <i className="fas fa-lightbulb"></i> Recommendations
                      </h4>
                      <ul className="recommendations-list">
                        {analysis.recommendations.map((rec, recIndex) => (
                          <li key={recIndex}>{rec}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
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


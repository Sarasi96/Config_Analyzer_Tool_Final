import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import ThemeToggle from '../components/ThemeToggle';
import axios from 'axios';
import '../styles/Index.css';

const Index = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [selectedZipFile, setSelectedZipFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleZipFileSelect = (file) => {
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.zip')) {
      showError('Please select a ZIP file');
      return;
    }

    if (file.size > 16 * 1024 * 1024) {
      showError('ZIP file is too large. Maximum size is 16MB.');
      return;
    }

    setSelectedZipFile(file);
    setError(null);
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files[0];
    handleZipFileSelect(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files);
    const zipFile = files.find(f => f.name.toLowerCase().endsWith('.zip'));
    if (zipFile) {
      handleZipFileSelect(zipFile);
    } else {
      showError('Please drop a ZIP file');
    }
  };

  const uploadZipFile = async () => {
    if (!selectedZipFile) return;

    setLoading(true);
    setProgress(0);
    setError(null);

    const formData = new FormData();
    formData.append('zipfile', selectedZipFile);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) return prev;
        return prev + Math.random() * 15;
      });
    }, 200);

    try {
      const response = await axios.post('/analyze-zip', formData);

      if (response.data.success) {
        setProgress(100);
        setResult(response.data);
      } else {
        showError(response.data.error || 'Failed to analyze ZIP file');
      }
    } catch (err) {
      console.error('Error:', err);
      showError('Network error. Please try again.');
    } finally {
      clearInterval(progressInterval);
      setLoading(false);
    }
  };

  const showError = (message) => {
    setError(message);
    setTimeout(() => setError(null), 5000);
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const viewReport = () => {
    navigate('/report', { state: { analyses: result.analyses } });
  };

  const clearZipFile = () => {
    setSelectedZipFile(null);
  };

  const resetAndAnalyzeAnother = () => {
    setSelectedZipFile(null);
    setResult(null);
    setProgress(0);
  };

  return (
    <div>
      <ThemeToggle />
      
      {error && (
        <div className="error-notification">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <i className="fas fa-exclamation-triangle"></i>
            <span>{error}</span>
            <button onClick={() => setError(null)} style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer', marginLeft: 'auto' }}>
              <i className="fas fa-times"></i>
            </button>
          </div>
        </div>
      )}

      <div className="container">
        <header className="header">
          <div className="header-content">
            <div className="header-title">
              <h1><i className="fas fa-cog"></i> Configuration Analyzer Tool</h1>
              <p>Upload your ACP file (ZIP) to analyze all XML files and get a combined report</p>
            </div>
            
            <div className="header-nav">
              {user && (
                <Link to="/profile" className="nav-user">
                  <i className="fas fa-user-circle"></i>
                  <span>{user.username}</span>
                  {user.role === 'admin' && (
                    <span className="user-badge">Admin</span>
                  )}
                </Link>
              )}
              
              {user && user.role === 'admin' && (
                <Link to="/admin" className="nav-button admin-btn">
                  <i className="fas fa-user-shield"></i>
                  <span>Admin Panel</span>
                </Link>
              )}
              
              <Link to="/rules" className="nav-button rules-btn">
                <i className="fas fa-book"></i>
                <span>Rules Manager</span>
              </Link>
              
              <button onClick={logout} className="nav-button logout-btn">
                <i className="fas fa-sign-out-alt"></i>
                <span>Logout</span>
              </button>
            </div>
          </div>
        </header>

        <main className="main-content">
          {!result && (
            <div className="upload-section">
              <div className="upload-card">
                <div 
                  className="upload-area" 
                  onClick={() => document.getElementById('zipInput').click()}
                  onDragOver={(e) => { e.preventDefault(); e.currentTarget.classList.add('dragover'); }}
                  onDragLeave={(e) => e.currentTarget.classList.remove('dragover')}
                  onDrop={(e) => { e.currentTarget.classList.remove('dragover'); handleDrop(e); }}
                >
                  <div className="upload-content">
                    <i className="fas fa-file-archive upload-icon"></i>
                    <h3>Upload your ACP file (ZIP)</h3>
                    <p>or <span className="upload-link">browse zip file</span></p>
                    <div className="supported-formats">
                      <small>Upload a ZIP file to automatically analyze all XML files</small>
                    </div>
                  </div>
                  <input 
                    type="file" 
                    id="zipInput" 
                    accept=".zip" 
                    hidden
                    onChange={handleFileInputChange}
                  />
                </div>
                
                {selectedZipFile && (
                  <div className="file-info">
                    <div style={{ background: '#e8f5e9', border: '2px solid #4caf50', borderRadius: '8px', padding: '15px', marginBottom: '15px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <i className="fas fa-file-archive" style={{ color: '#4caf50', fontSize: '1.5em' }}></i>
                        <div style={{ flex: 1 }}>
                          <div style={{ fontWeight: 'bold', color: '#2e7d32' }}>{selectedZipFile.name}</div>
                          <div style={{ color: '#666', fontSize: '0.9em' }}>{formatFileSize(selectedZipFile.size)}</div>
                        </div>
                        <button onClick={clearZipFile} style={{ background: '#f44336', color: 'white', border: 'none', padding: '8px 12px', borderRadius: '4px', cursor: 'pointer' }}>
                          <i className="fas fa-times"></i>
                        </button>
                      </div>
                    </div>
                  </div>
                )}

                <div className="analysis-controls">
                  <button 
                    className="analyze-btn" 
                    onClick={uploadZipFile}
                    disabled={!selectedZipFile || loading}
                  >
                    <i className="fas fa-search"></i>
                    <span>Analyze</span>
                  </button>
                </div>
              </div>

              <div className="features-section">
                <h3>Features:</h3>
                <div className="features-grid">
                  <div className="feature-item">
                    <i className="fas fa-file-archive"></i>
                    <span>Extract ZIP Files</span>
                  </div>
                  <div className="feature-item">
                    <i className="fas fa-list"></i>
                    <span>View All Files</span>
                  </div>
                  <div className="feature-item">
                    <i className="fas fa-code"></i>
                    <span>View File Contents</span>
                  </div>
                  <div className="feature-item">
                    <i className="fas fa-search"></i>
                    <span>Analyze Code</span>
                  </div>
                  <div className="feature-item">
                    <i className="fas fa-download"></i>
                    <span>Easy Access</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {loading && (
            <div className="loading-section fade-in">
              <div className="loading-card">
                <div className="loading-spinner">
                  <i className="fas fa-cog fa-spin"></i>
                </div>
                <h3>Analyzing ZIP file...</h3>
                <p>Please wait while we extract and analyze all XML files</p>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${progress}%` }}></div>
                </div>
              </div>
            </div>
          )}

          {result && !loading && (
            <div className="analysis-success">
              <div style={{ fontSize: '4em', color: '#10B981', marginBottom: '20px' }}>
                <i className="fas fa-check-circle"></i>
              </div>
              <h2 style={{ color: '#1F2937', marginBottom: '15px' }}>Analysis Complete!</h2>
              <div style={{ background: '#F9FAFB', padding: '20px', borderRadius: '8px', margin: '20px 0' }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '15px', marginBottom: '15px' }}>
                  <div style={{ background: 'white', padding: '15px', borderRadius: '6px', borderLeft: '4px solid #9F7AEA' }}>
                    <div style={{ fontSize: '2em', fontWeight: 'bold', color: '#9F7AEA' }}>{result.xml_count}</div>
                    <div style={{ color: '#6B7280', fontSize: '0.9em' }}>XML Files Found</div>
                  </div>
                  <div style={{ background: 'white', padding: '15px', borderRadius: '6px', borderLeft: '4px solid #10B981' }}>
                    <div style={{ fontSize: '2em', fontWeight: 'bold', color: '#10B981' }}>{result.analyzed_count}</div>
                    <div style={{ color: '#6B7280', fontSize: '0.9em' }}>Files Analyzed</div>
                  </div>
                </div>
                <div style={{ color: '#6B7280', marginTop: '10px' }}>
                  <i className="fas fa-info-circle"></i> All XML files have been analyzed according to IFS standards
                </div>
              </div>
              <button onClick={viewReport} className="view-report-btn">
                <i className="fas fa-file-alt"></i>
                <span>View Full Report</span>
              </button>
              <div style={{ marginTop: '20px' }}>
                <button onClick={resetAndAnalyzeAnother} className="analyze-another-btn">
                  <i className="fas fa-upload"></i> Analyze Another File
                </button>
              </div>
            </div>
          )}
        </main>

        <footer className="footer">
          <p>Configuration Analyzer Tool • Built with React + Flask</p>
        </footer>
      </div>
    </div>
  );
};

export default Index;


import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import '../styles/Login.css';

const Register = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { register } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!username || !password) {
      setError('Username and password are required');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (password.length < 4) {
      setError('Password must be at least 4 characters long');
      return;
    }

    if (username.length < 3) {
      setError('Username must be at least 3 characters long');
      return;
    }

    setLoading(true);

    try {
      const result = await register(username, password, confirmPassword);
      if (result.success) {
        navigate('/');
      } else {
        setError(result.error || 'Registration failed');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="logo">
          <i className="fas fa-user-plus"></i>
          <h1>Create Account</h1>
          <p>IFS Configuration Analyzer</p>
        </div>

        {error && (
          <div className="error-message">
            <i className="fas fa-exclamation-circle"></i>
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="username">
              <i className="fas fa-user"></i> Username
            </label>
            <input 
              type="text" 
              className="form-input" 
              id="username" 
              placeholder="Choose a username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              autoFocus
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="password">
              <i className="fas fa-lock"></i> Password
            </label>
            <input 
              type="password" 
              className="form-input" 
              id="password" 
              placeholder="Choose a password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="confirmPassword">
              <i className="fas fa-lock"></i> Confirm Password
            </label>
            <input 
              type="password" 
              className="form-input" 
              id="confirmPassword" 
              placeholder="Confirm your password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn-login" disabled={loading}>
            <i className="fas fa-user-plus"></i> {loading ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <div style={{ textAlign: 'center', margin: '24px 0', position: 'relative' }}>
          <div style={{ position: 'absolute', left: 0, top: '50%', width: '100%', height: '1px', background: '#e0e0e0' }}></div>
          <span style={{ background: 'white', padding: '0 16px', position: 'relative', color: '#666', fontSize: '0.9em' }}>Already have an account?</span>
        </div>

        <Link to="/login" className="btn-register">
          <i className="fas fa-sign-in-alt"></i> Sign In
        </Link>
      </div>

      <div className="footer">
        <p>Powered by Flask • Built with ❤️</p>
      </div>
    </div>
  );
};

export default Register;


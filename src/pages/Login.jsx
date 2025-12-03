import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import '../styles/Login.css';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const success = await login(username, password);
      if (success) {
        navigate('/');
      } else {
        setError('Invalid username or password');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="logo">
          <i className="fas fa-cogs"></i>
          <h1>Welcome Back</h1>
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
              placeholder="Enter your username"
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
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn-login" disabled={loading}>
            <i className="fas fa-sign-in-alt"></i> {loading ? 'Signing In...' : 'Sign In'}
          </button>
        </form>

        <div style={{ textAlign: 'center', margin: '24px 0', position: 'relative' }}>
          <div style={{ position: 'absolute', left: 0, top: '50%', width: '100%', height: '1px', background: '#e0e0e0' }}></div>
          <span style={{ background: 'white', padding: '0 16px', position: 'relative', color: '#666', fontSize: '0.9em' }}>Don't have an account?</span>
        </div>

        <Link to="/register" className="btn-register">
          <i className="fas fa-user-plus"></i> Create New Account
        </Link>

        <div className="info-box">
          <h3><i className="fas fa-info-circle"></i> Default Credentials</h3>
          <p><strong>Admin:</strong> username: <code>admin</code>, password: <code>admin123</code></p>
          <p><strong>User:</strong> username: <code>user</code>, password: <code>user123</code></p>
        </div>
      </div>

      <div className="footer">
        <p>Powered by Flask • Built with ❤️</p>
      </div>
    </div>
  );
};

export default Login;


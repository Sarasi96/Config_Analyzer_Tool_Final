import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import ThemeToggle from '../components/ThemeToggle';
import '../styles/Profile.css';

const Profile = () => {
  const { user, logout } = useAuth();

  if (!user) {
    return <div>Loading...</div>;
  }

  return (
    <div>
      <ThemeToggle />
      
      <div className="container">
        <div className="profile-container">
          <div className="profile-header">
            <div className="profile-avatar">
              <i className="fas fa-user-circle"></i>
            </div>
            <h1>{user.username}</h1>
            <div className={`role-badge ${user.role}`}>
              {user.role === 'admin' ? 'Administrator' : 'User'}
            </div>
          </div>

          <div className="profile-details">
            <div className="detail-row">
              <span className="detail-label">
                <i className="fas fa-user"></i> Username
              </span>
              <span className="detail-value">{user.username}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">
                <i className="fas fa-shield-alt"></i> Role
              </span>
              <span className="detail-value">{user.role}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">
                <i className="fas fa-key"></i> User ID
              </span>
              <span className="detail-value">{user.id}</span>
            </div>
          </div>

          <div className="profile-actions">
            <Link to="/" className="btn btn-primary">
              <i className="fas fa-home"></i> Back to Home
            </Link>
            {user.role === 'admin' && (
              <Link to="/admin" className="btn btn-info">
                <i className="fas fa-user-shield"></i> Admin Panel
              </Link>
            )}
            <Link to="/rules" className="btn btn-secondary">
              <i className="fas fa-book"></i> Rules Manager
            </Link>
            <button onClick={logout} className="btn btn-danger">
              <i className="fas fa-sign-out-alt"></i> Logout
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;


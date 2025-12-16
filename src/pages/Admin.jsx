import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import ThemeToggle from '../components/ThemeToggle';
import axios from 'axios';
import '../styles/Admin.css';

const Admin = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('users');
  const [users, setUsers] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [stats, setStats] = useState(null);
  const [showUserModal, setShowUserModal] = useState(false);
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [confirmAction, setConfirmAction] = useState(null);
  const [successMessage, setSuccessMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  useEffect(() => {
    loadStatistics();
    loadUsers();
    loadSessions();

    const interval = setInterval(() => {
      if (activeTab === 'sessions') {
        loadSessions();
      }
    }, 30000);

    return () => clearInterval(interval);
  }, [activeTab]);

  const loadStatistics = async () => {
    try {
      const response = await axios.get('/api/admin/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error loading statistics:', error);
    }
  };

  const loadUsers = async () => {
    try {
      const response = await axios.get('/api/admin/users');
      setUsers(response.data.users);
    } catch (error) {
      console.error('Error loading users:', error);
    }
  };

  const loadSessions = async () => {
    try {
      const response = await axios.get('/api/admin/sessions');
      setSessions(response.data.sessions);
    } catch (error) {
      console.error('Error loading sessions:', error);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString();
  };

  const showSuccess = (message) => {
    setSuccessMessage(message);
    setTimeout(() => setSuccessMessage(''), 5000);
  };

  const showError = (message) => {
    setErrorMessage(message);
    setTimeout(() => setErrorMessage(''), 5000);
  };

  // User Management
  const openCreateUserModal = () => {
    setEditingUser(null);
    setShowUserModal(true);
  };

  const openEditUserModal = (userId) => {
    const user = users.find(u => u.id === userId);
    setEditingUser(user);
    setShowUserModal(true);
  };

  const closeUserModal = () => {
    setShowUserModal(false);
    setEditingUser(null);
  };

  const handleUserFormSubmit = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const username = formData.get('username');
    const password = formData.get('password');
    const role = formData.get('role');

    try {
      if (editingUser) {
        await axios.put(`/api/admin/users/${editingUser.id}`, { username, role });
        showSuccess('User updated successfully');
      } else {
        await axios.post('/api/admin/users', { username, password, role });
        showSuccess('User created successfully');
      }
      closeUserModal();
      loadUsers();
      loadStatistics();
    } catch (error) {
      showError(error.response?.data?.error || 'Failed to save user');
    }
  };

  const confirmDeleteUser = (userId, username) => {
    setConfirmAction({
      message: `Are you sure you want to delete user "${username}"? This action cannot be undone.`,
      action: () => deleteUser(userId)
    });
    setShowConfirmModal(true);
  };

  const deleteUser = async (userId) => {
    try {
      await axios.delete(`/api/admin/users/${userId}`);
      showSuccess('User deleted successfully');
      closeConfirmModal();
      loadUsers();
      loadStatistics();
      loadSessions();
    } catch (error) {
      showError(error.response?.data?.error || 'Failed to delete user');
      closeConfirmModal();
    }
  };

  // Password Management
  const openPasswordModal = (userId) => {
    setEditingUser({ id: userId });
    setShowPasswordModal(true);
  };

  const closePasswordModal = () => {
    setShowPasswordModal(false);
    setEditingUser(null);
  };

  const handlePasswordFormSubmit = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const newPassword = formData.get('newPassword');
    const confirmPassword = formData.get('confirmPassword');

    if (newPassword !== confirmPassword) {
      showError('Passwords do not match');
      return;
    }

    if (newPassword.length < 4) {
      showError('Password must be at least 4 characters long');
      return;
    }

    try {
      await axios.post(`/api/admin/users/${editingUser.id}/password`, { password: newPassword });
      showSuccess('Password changed successfully');
      closePasswordModal();
    } catch (error) {
      showError(error.response?.data?.error || 'Failed to change password');
    }
  };

  // Session Management
  const confirmRevokeSession = (token) => {
    setConfirmAction({
      message: 'Are you sure you want to revoke this session? The user will be logged out.',
      action: () => revokeSession(token)
    });
    setShowConfirmModal(true);
  };

  const revokeSession = async (token) => {
    try {
      await axios.delete(`/api/admin/sessions/${token}`);
      showSuccess('Session revoked successfully');
      closeConfirmModal();
      loadSessions();
      loadStatistics();
    } catch (error) {
      showError(error.response?.data?.error || 'Failed to revoke session');
      closeConfirmModal();
    }
  };

  const confirmRevokeUserSessions = (userId, username) => {
    setConfirmAction({
      message: `Are you sure you want to revoke all sessions for user "${username}"?`,
      action: () => revokeUserSessions(userId)
    });
    setShowConfirmModal(true);
  };

  const revokeUserSessions = async (userId) => {
    try {
      await axios.delete(`/api/admin/sessions/user/${userId}`);
      showSuccess('All user sessions revoked successfully');
      closeConfirmModal();
      loadSessions();
      loadStatistics();
    } catch (error) {
      showError(error.response?.data?.error || 'Failed to revoke sessions');
      closeConfirmModal();
    }
  };

  const closeConfirmModal = () => {
    setShowConfirmModal(false);
    setConfirmAction(null);
  };

  return (
    <div>
      <ThemeToggle />

      <div className="admin-container">
        {/* Header */}
        <div className="admin-header">
          <h1><i className="fas fa-user-shield"></i> Admin Panel</h1>
          <p>
            Welcome, <Link to="/profile" style={{ color: 'var(--accent-primary)', textDecoration: 'none', fontWeight: 'bold' }}>{user.username}</Link> - Manage users, sessions, and system settings
          </p>
          <div className="admin-nav">
            <Link to="/" className="nav-home">
              <i className="fas fa-home"></i>
              <span>Home</span>
            </Link>
            <Link to="/rules" className="nav-rules">
              <i className="fas fa-book"></i>
              <span>Rules Manager</span>
            </Link>
            <button onClick={logout} className="nav-logout">
              <i className="fas fa-sign-out-alt"></i>
              <span>Logout</span>
            </button>
          </div>
        </div>

        {/* Statistics Grid */}
        {stats && (
          <div className="stats-grid">
            <div className="stat-card users">
              <div className="stat-icon"><i className="fas fa-users"></i></div>
              <h3>Total Users</h3>
              <div className="stat-value">{stats.users.total_users}</div>
              <div className="stat-details">
                {stats.users.admin_users} admins, {stats.users.regular_users} users
              </div>
            </div>
            <div className="stat-card rules">
              <div className="stat-icon"><i className="fas fa-book"></i></div>
              <h3>Validation Rules</h3>
              <div className="stat-value">{stats.rules.total}</div>
              <div className="stat-details">{stats.rules.critical} critical rules</div>
            </div>
            <div className="stat-card sessions">
              <div className="stat-icon"><i className="fas fa-clock"></i></div>
              <h3>Active Sessions</h3>
              <div className="stat-value">{stats.users.active_sessions}</div>
              <div className="stat-details">Currently logged in</div>
            </div>
            <div className="stat-card analyses">
              <div className="stat-icon"><i className="fas fa-chart-line"></i></div>
              <h3>Analysis Run</h3>
              <div className="stat-value">{stats.system.analyses_run}</div>
              <div className="stat-details">Total configurations analyzed</div>
            </div>
          </div>
        )}

        {/* Alert Messages */}
        {successMessage && (
          <div className="alert alert-success active">{successMessage}</div>
        )}
        {errorMessage && (
          <div className="alert alert-error active">{errorMessage}</div>
        )}

        {/* Tabs */}
        <div className="tabs">
          <button className={`tab ${activeTab === 'users' ? 'active' : ''}`} onClick={() => setActiveTab('users')}>
            <i className="fas fa-users"></i> Users
          </button>
          <button className={`tab ${activeTab === 'sessions' ? 'active' : ''}`} onClick={() => setActiveTab('sessions')}>
            <i className="fas fa-clock"></i> Active Sessions
          </button>
        </div>

        {/* Users Tab */}
        {activeTab === 'users' && (
          <div className="tab-content active">
            <div className="admin-section">
              <h2>
                <i className="fas fa-users"></i>
                User Management
              </h2>
              <div className="section-controls">
                <button className="btn btn-primary" onClick={openCreateUserModal}>
                  <i className="fas fa-user-plus"></i>
                  <span>Add New User</span>
                </button>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Role</th>
                    <th>Created</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map(u => (
                    <tr key={u.id}>
                      <td>{u.id}</td>
                      <td><strong>{u.username}</strong></td>
                      <td>
                        <span className={`badge badge-${u.role}`}>
                          {u.role === 'admin' ? '👑 Admin' : '👤 User'}
                        </span>
                      </td>
                      <td>{formatDate(u.created_at)}</td>
                      <td>
                        <div style={{ display: 'flex', gap: '8px', justifyContent: 'flex-start' }}>
                          <button className="btn btn-primary btn-icon-only" onClick={() => openEditUserModal(u.id)} title="Edit User">
                            <i className="fas fa-edit"></i>
                          </button>
                          <button className="btn btn-warning btn-icon-only" onClick={() => openPasswordModal(u.id)} title="Change Password">
                            <i className="fas fa-key"></i>
                          </button>
                          <button className="btn btn-danger btn-icon-only" onClick={() => confirmDeleteUser(u.id, u.username)} title="Delete User">
                            <i className="fas fa-trash"></i>
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Sessions Tab */}
        {activeTab === 'sessions' && (
          <div className="tab-content active">
            <div className="admin-section">
              <h2>
                <i className="fas fa-clock"></i>
                Active Sessions
              </h2>
              <div className="section-controls">
                <button className="btn btn-primary" onClick={loadSessions}>
                  <i className="fas fa-sync"></i>
                  <span>Refresh</span>
                </button>
              </div>

              <table className="data-table">
                <thead>
                  <tr>
                    <th>User</th>
                    <th>Role</th>
                    <th>Token</th>
                    <th>Created</th>
                    <th>Last Activity</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {sessions.map(s => (
                    <tr key={s.token}>
                      <td><strong>{s.username}</strong></td>
                      <td>
                        <span className={`badge badge-${s.role}`}>
                          {s.role === 'admin' ? '👑 Admin' : '👤 User'}
                        </span>
                      </td>
                      <td>
                        <span className="token-display">{s.token.substring(0, 20)}...</span>
                      </td>
                      <td>{formatDate(s.created_at)}</td>
                      <td>{formatDate(s.last_activity)}</td>
                      <td>
                        <button className="btn btn-danger btn-small" onClick={() => confirmRevokeSession(s.token)}>
                          <i className="fas fa-ban"></i> Revoke
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      {/* Create/Edit User Modal */}
      {showUserModal && (
        <div className="modal active">
          <div className="modal-content">
            <div className="modal-header">
              <h3>{editingUser ? 'Edit User' : 'Add New User'}</h3>
              <button className="modal-close" onClick={closeUserModal}>
                <i className="fas fa-times"></i>
              </button>
            </div>
            <form onSubmit={handleUserFormSubmit}>
              <div className="form-group">
                <label>Username</label>
                <input type="text" name="username" defaultValue={editingUser?.username || ''} required />
              </div>
              {!editingUser && (
                <div className="form-group">
                  <label>Password</label>
                  <input type="password" name="password" required />
                </div>
              )}
              <div className="form-group">
                <label>Role</label>
                <select name="role" defaultValue={editingUser?.role || 'user'} required>
                  <option value="user">User</option>
                  <option value="admin">Admin</option>
                </select>
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-danger" onClick={closeUserModal}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-success">
                  <i className="fas fa-save"></i>
                  Save User
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Change Password Modal */}
      {showPasswordModal && (
        <div className="modal active">
          <div className="modal-content">
            <div className="modal-header">
              <h3>Change Password</h3>
              <button className="modal-close" onClick={closePasswordModal}>
                <i className="fas fa-times"></i>
              </button>
            </div>
            <form onSubmit={handlePasswordFormSubmit}>
              <div className="form-group">
                <label>New Password</label>
                <input type="password" name="newPassword" required />
              </div>
              <div className="form-group">
                <label>Confirm Password</label>
                <input type="password" name="confirmPassword" required />
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-danger" onClick={closePasswordModal}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-success">
                  <i className="fas fa-key"></i>
                  Change Password
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Confirm Modal */}
      {showConfirmModal && confirmAction && (
        <div className="modal active">
          <div className="modal-content">
            <div className="modal-header">
              <h3>Confirm Action</h3>
              <button className="modal-close" onClick={closeConfirmModal}>
                <i className="fas fa-times"></i>
              </button>
            </div>
            <p style={{ color: 'var(--text-primary)', margin: '20px 0' }}>
              {confirmAction.message}
            </p>
            <div className="modal-footer">
              <button type="button" className="btn btn-primary" onClick={closeConfirmModal}>
                Cancel
              </button>
              <button type="button" className="btn btn-danger" onClick={confirmAction.action}>
                <i className="fas fa-check"></i>
                Confirm
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Admin;


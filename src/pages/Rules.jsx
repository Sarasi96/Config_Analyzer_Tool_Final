import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import ThemeToggle from '../components/ThemeToggle';
import axios from 'axios';
import '../styles/Rules.css';

const Rules = () => {
  const { user, logout } = useAuth();
  const [rules, setRules] = useState([]);
  const [filteredRules, setFilteredRules] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalRules: 0,
    totalTopics: 0,
    criticalRules: 0,
    recentlyUpdated: 0
  });
  const [searchText, setSearchText] = useState('');
  const [topicFilter, setTopicFilter] = useState('');
  const [severityFilter, setSeverityFilter] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editingRule, setEditingRule] = useState(null);
  const [collapsedSections, setCollapsedSections] = useState({});
  const [refinementInfo, setRefinementInfo] = useState(null);

  useEffect(() => {
    loadRules();
  }, []);

  useEffect(() => {
    filterRules();
  }, [searchText, topicFilter, severityFilter, rules]);

  const loadRules = async () => {
    try {
      const response = await axios.get('/api/rules');
      const data = response.data;
      
      setRules(data.rules);
      setCategories(data.categories);
      setStats({
        totalRules: data.total_rules,
        totalTopics: Object.keys(data.by_category).length,
        criticalRules: data.by_severity.critical || 0,
        recentlyUpdated: data.recently_updated || 0
      });
      setLoading(false);
    } catch (error) {
      console.error('Error loading rules:', error);
      setLoading(false);
    }
  };

  const filterRules = () => {
    let filtered = [...rules];

    if (searchText) {
      filtered = filtered.filter(rule => 
        rule.id.toLowerCase().includes(searchText.toLowerCase()) ||
        rule.name.toLowerCase().includes(searchText.toLowerCase()) ||
        (rule.description && rule.description.toLowerCase().includes(searchText.toLowerCase()))
      );
    }

    if (topicFilter) {
      filtered = filtered.filter(rule => rule.category === topicFilter);
    }

    if (severityFilter) {
      filtered = filtered.filter(rule => rule.severity === severityFilter);
    }

    setFilteredRules(filtered);
  };

  const groupByCategory = (rulesArray) => {
    return rulesArray.reduce((acc, rule) => {
      const category = rule.category || 'other';
      if (!acc[category]) {
        acc[category] = [];
      }
      acc[category].push(rule);
      return acc;
    }, {});
  };

  // Define the order of categories as they appear in the YAML file
  const categoryOrder = [
    'configuration_packages',      // 01. ACP
    'custom_attributes',           // 02. Custom Attributes/Fields
    'custom_events',               // 03. Custom Events
    'data_migration',              // 04. Data Migration
    'lobby',                       // 05. Lobby
    'quick_reports',               // 06. Quick Reports
    'workflows',                   // 07. Workflows
    'workflow_validation',         // 08. Workflow (BPA) Validation
    'performance',                 // 09. Performance Bottleneck Detection
    'configuration_best_practices' // 10. Configuration Best Practices
  ];

  const formatCategoryName = (category) => {
    const categoryMap = {
      'configuration_packages': 'Application Configuration Packages (ACP)',
      'custom_attributes': 'Custom Attributes/Fields',
      'custom_events': 'Custom Events',
      'data_migration': 'Data Migration',
      'lobby': 'Lobby Elements',
      'quick_reports': 'Quick Reports',
      'workflows': 'Workflows',
      'workflow_validation': 'Workflow (BPA) Validation',
      'performance': 'Performance Bottleneck Detection',
      'configuration_best_practices': 'Configuration Best Practices',
      'naming_conventions': 'Naming Conventions',
      'structure_requirements': 'Structure Requirements',
      'deprecated_features': 'Deprecated Features',
      'validation_rules': 'Validation Rules',
      'security_standards': 'Security Standards',
      'best_practices': 'Best Practices',
      'layering_principles': 'Layering Principles',
      'sql_quality': 'SQL Quality Standards'
    };
    return categoryMap[category] || category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const sortCategoriesByOrder = (categories) => {
    // Create a copy to avoid mutating the original array
    return [...categories].sort((a, b) => {
      const indexA = categoryOrder.indexOf(a);
      const indexB = categoryOrder.indexOf(b);
      
      // If both are in the order list, sort by their position
      if (indexA !== -1 && indexB !== -1) {
        return indexA - indexB;
      }
      // If only A is in the list, A comes first
      if (indexA !== -1) {
        return -1;
      }
      // If only B is in the list, B comes first
      if (indexB !== -1) {
        return 1;
      }
      // If neither is in the list, sort alphabetically
      return a.localeCompare(b);
    });
  };

  const toggleSection = (category) => {
    setCollapsedSections(prev => ({
      ...prev,
      [category]: !prev[category]
    }));
  };

  const showAddRuleModal = () => {
    setEditingRule(null);
    setShowModal(true);
  };

  const editRule = (ruleId) => {
    const rule = rules.find(r => r.id === ruleId);
    setEditingRule(rule);
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingRule(null);
    setRefinementInfo(null);
  };

  const saveRule = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const ruleData = {
      id: formData.get('ruleId'),
      code: formData.get('ruleCode'),
      name: formData.get('ruleName'),
      category: formData.get('ruleCategory'),
      severity: formData.get('ruleSeverity'),
      description: formData.get('ruleDescription'),
      rationale: formData.get('ruleRationale'),
      recommendation: formData.get('ruleRecommendation'),
      tags: formData.get('ruleTags') ? formData.get('ruleTags').split(',').map(t => t.trim()) : []
    };

    try {
      let response;
      if (editingRule) {
        response = await axios.put(`/api/rules/${editingRule.id}`, ruleData);
      } else {
        response = await axios.post('/api/rules', ruleData);
      }
      
      // Show refinement feedback
      if (response.data.refinement) {
        setRefinementInfo(response.data.refinement);
        
        // Show success message with quality score
        const qualityEmoji = {
          'excellent': '🌟',
          'good': '✅',
          'fair': '👍',
          'needs-improvement': '⚠️'
        };
        const emoji = qualityEmoji[response.data.refinement.quality_score] || '✅';
        alert(`${emoji} Rule saved successfully!\n\nQuality Score: ${response.data.refinement.quality_score}\n\n${
          response.data.refinement.enhancements.length > 0 
            ? 'Enhancements applied:\n• ' + response.data.refinement.enhancements.join('\n• ')
            : 'No enhancements needed'
        }${
          response.data.refinement.warnings.length > 0
            ? '\n\nWarnings:\n• ' + response.data.refinement.warnings.join('\n• ')
            : ''
        }`);
      }
      
      closeModal();
      loadRules();
    } catch (error) {
      const errorData = error.response?.data;
      if (errorData && errorData.validation_errors) {
        alert('❌ Validation Failed:\n\n' +
          'Errors:\n• ' + errorData.validation_errors.join('\n• ') +
          (errorData.warnings && errorData.warnings.length > 0
            ? '\n\nWarnings:\n• ' + errorData.warnings.join('\n• ')
            : '')
        );
      } else {
        alert(errorData?.error || 'Failed to save rule');
      }
    }
  };

  const deleteRule = async (ruleId) => {
    if (!window.confirm('Are you sure you want to delete this rule?')) return;

    try {
      await axios.delete(`/api/rules/${ruleId}`);
      loadRules();
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to delete rule');
    }
  };

  const isAdmin = user && user.role === 'admin';
  const rulesByCategory = groupByCategory(filteredRules);

  return (
    <div>
      <ThemeToggle />

      <div className="rules-container">
        {/* Header */}
        <div className="rules-header">
          <div>
            <h1><i className="fas fa-book"></i> Rules Manager</h1>
            <p>
              {isAdmin ? 'Manage IFS Configuration Standards & Best Practices' : 'View IFS Configuration Standards & Best Practices (Read-Only)'}
            </p>
          </div>
          <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
            {user && (
              <Link to="/profile" style={{ color: 'rgba(255,255,255,0.9)', marginRight: '10px', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '5px' }}>
                <i className="fas fa-user"></i> {user.username}
                {user.role === 'admin' && (
                  <span style={{ background: 'rgba(255,255,255,0.2)', padding: '2px 8px', borderRadius: '4px', fontSize: '0.85em', marginLeft: '5px' }}>Admin</span>
                )}
              </Link>
            )}
            {isAdmin && (
              <>
                <button className="add-rule-btn" onClick={showAddRuleModal}>
                  <i className="fas fa-plus"></i> Add New Rule
                </button>
                <Link to="/admin" className="btn btn-secondary" style={{ background: '#2196F3' }}>
                  <i className="fas fa-user-shield"></i> Admin Panel
                </Link>
              </>
            )}
            <Link to="/" className="btn btn-secondary">
              <i className="fas fa-home"></i> Home
            </Link>
            <button onClick={logout} className="btn btn-logout">
              <i className="fas fa-sign-out-alt"></i> Logout
            </button>
          </div>
        </div>

        {/* Statistics */}
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-number">{stats.totalRules}</div>
            <div className="stat-label">Total Rules</div>
          </div>
          <div className="stat-card">
            <div className="stat-number">{stats.totalTopics}</div>
            <div className="stat-label">Topics</div>
          </div>
          <div className="stat-card">
            <div className="stat-number">{stats.criticalRules}</div>
            <div className="stat-label">Critical Rules</div>
          </div>
          <div className="stat-card">
            <div className="stat-number">{stats.recentlyUpdated}</div>
            <div className="stat-label">Recently Updated</div>
          </div>
        </div>

        {/* Controls */}
        <div className="rules-controls">
          <div className="search-box">
            <input 
              type="text" 
              placeholder="Search rules by name, ID, or description..."
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
          </div>
          <div className="filter-group">
            <select 
              className="filter-select"
              value={topicFilter}
              onChange={(e) => setTopicFilter(e.target.value)}
            >
              <option value="">All Topics</option>
              {categories.map(cat => (
                <option key={cat.id} value={cat.id}>{cat.name}</option>
              ))}
            </select>
            <select 
              className="filter-select"
              value={severityFilter}
              onChange={(e) => setSeverityFilter(e.target.value)}
            >
              <option value="">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
              <option value="info">Info</option>
            </select>
          </div>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Loading rules...</p>
          </div>
        )}

        {/* Rules by Topics */}
        {!loading && (
          <div className="topics-container">
            {sortCategoriesByOrder(Object.keys(rulesByCategory)).map(category => (
              <div 
                key={category} 
                className={`topic-section ${collapsedSections[category] ? 'collapsed' : ''}`}
              >
                <div className="topic-header" onClick={() => toggleSection(category)}>
                  <div className="topic-title">
                    <i className="fas fa-chevron-down toggle-icon"></i>
                    {formatCategoryName(category)}
                    <span className="topic-count">{rulesByCategory[category].length}</span>
                  </div>
                </div>
                <div className="rules-grid">
                  {rulesByCategory[category].map(rule => (
                    <div key={rule.id} className="rule-card">
                      <div className="rule-header-row">
                        <div className="rule-id-name">
                          <span className="rule-id">{rule.id}</span>
                          <span className="rule-name">{rule.name}</span>
                        </div>
                        <span className={`severity-badge severity-${rule.severity}`}>
                          {rule.severity.toUpperCase()}
                        </span>
                      </div>
                      <div className="rule-description">
                        {rule.description ? rule.description.split('\n')[0] : 'No description'}
                      </div>
                      {isAdmin && (
                        <div className="rule-actions">
                          <button className="btn btn-edit btn-icon-only" onClick={() => editRule(rule.id)} title="Edit Rule">
                            <i className="fas fa-edit"></i>
                          </button>
                          <button className="btn btn-delete btn-icon-only" onClick={() => deleteRule(rule.id)} title="Delete Rule">
                            <i className="fas fa-trash"></i>
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Rule Editor Modal */}
      {showModal && (
        <div className="modal show">
          <div className="modal-content">
            <div className="modal-header">
              <h2 className="modal-title">{editingRule ? 'Edit Rule' : 'Add New Rule'}</h2>
              <button className="close-modal" onClick={closeModal}>&times;</button>
            </div>
            <form onSubmit={saveRule}>
              <div className="form-row">
                <div className="form-group">
                  <label className="form-label">Rule ID *</label>
                  <input 
                    type="text" 
                    className="form-control" 
                    name="ruleId" 
                    defaultValue={editingRule?.id || ''}
                    placeholder="IFS-XXX-001" 
                    required 
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Code *</label>
                  <input 
                    type="text" 
                    className="form-control" 
                    name="ruleCode" 
                    defaultValue={editingRule?.code || ''}
                    placeholder="XXX-001" 
                    required 
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Name *</label>
                <input 
                  type="text" 
                  className="form-control" 
                  name="ruleName" 
                  defaultValue={editingRule?.name || ''}
                  placeholder="Rule Name" 
                  required 
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label className="form-label">Category *</label>
                  <select className="form-control" name="ruleCategory" defaultValue={editingRule?.category || ''} required>
                    <option value="">Select Category</option>
                    <option value="naming_conventions">Naming Conventions</option>
                    <option value="structure_requirements">Structure Requirements</option>
                    <option value="deprecated_features">Deprecated Features</option>
                    <option value="validation_rules">Validation Rules</option>
                    <option value="security_standards">Security Standards</option>
                    <option value="best_practices">Best Practices</option>
                    <option value="layering_principles">Layering Principles</option>
                    <option value="sql_quality">SQL Quality</option>
                    <option value="performance">Performance</option>
                    <option value="workflows">Workflows</option>
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label">Severity *</label>
                  <select className="form-control" name="ruleSeverity" defaultValue={editingRule?.severity || 'medium'} required>
                    <option value="critical">Critical</option>
                    <option value="high">High</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                    <option value="info">Info</option>
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Description *</label>
                <textarea className="form-control" name="ruleDescription" defaultValue={editingRule?.description || ''} required></textarea>
              </div>

              <div className="form-group">
                <label className="form-label">Rationale</label>
                <textarea className="form-control" name="ruleRationale" defaultValue={editingRule?.rationale || ''}></textarea>
              </div>

              <div className="form-group">
                <label className="form-label">Recommendation *</label>
                <textarea className="form-control" name="ruleRecommendation" defaultValue={editingRule?.recommendation || ''} required></textarea>
              </div>

              <div className="form-group">
                <label className="form-label">Tags (comma-separated)</label>
                <input 
                  type="text" 
                  className="form-control" 
                  name="ruleTags" 
                  defaultValue={editingRule?.tags ? editingRule.tags.join(', ') : ''}
                  placeholder="tag1, tag2, tag3" 
                />
              </div>

              <div className="form-actions">
                <button type="button" className="btn btn-secondary" onClick={closeModal}>Cancel</button>
                <button type="submit" className="btn btn-primary">
                  <i className="fas fa-save"></i> Save Rule
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Rules;


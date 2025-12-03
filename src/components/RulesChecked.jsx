import React, { useState } from 'react';

const RulesChecked = ({ rulesChecked }) => {
  const [expandedSection, setExpandedSection] = useState('all');

  if (!rulesChecked || rulesChecked.length === 0) {
    return null;
  }

  const passedRules = rulesChecked.filter(r => r.status === 'passed');
  const failedRules = rulesChecked.filter(r => r.status === 'failed');
  const notApplicableRules = rulesChecked.filter(r => r.status === 'not_applicable');

  const totalRules = rulesChecked.length;
  const passedCount = passedRules.length;
  const failedCount = failedRules.length;
  const notApplicableCount = notApplicableRules.length;
  const passRate = totalRules > 0 ? Math.round((passedCount / totalRules) * 100) : 0;

  const toggleSection = (section) => {
    setExpandedSection(expandedSection === section ? null : section);
  };

  return (
    <div style={{
      background: 'var(--bg-secondary)',
      padding: '25px',
      borderRadius: '12px',
      marginTop: '20px',
      boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
    }}>
      <h3 style={{
        margin: '0 0 20px 0',
        color: 'var(--text-primary)',
        fontSize: '1.3em',
        display: 'flex',
        alignItems: 'center',
        gap: '10px'
      }}>
        <i className="fas fa-clipboard-check" style={{ color: '#667eea' }}></i>
        Rules Validation Summary
      </h3>

      {/* Statistics Grid - Only Failed */}
      {failedCount > 0 ? (
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr',
          gap: '15px',
          marginBottom: '20px'
        }}>
          <div style={{
            background: 'var(--bg-tertiary)',
            padding: '15px',
            borderRadius: '8px',
            borderLeft: '4px solid #EF4444',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '2em', fontWeight: 'bold', color: '#EF4444' }}>{failedCount}</div>
            <div style={{ fontSize: '0.8em', color: 'var(--text-secondary)', textTransform: 'uppercase' }}>
              Failed
            </div>
          </div>
        </div>
      ) : (
        <div style={{
          background: 'var(--bg-tertiary)',
          padding: '20px',
          borderRadius: '8px',
          borderLeft: '4px solid #10B981',
          textAlign: 'center',
          marginBottom: '20px'
        }}>
          <div style={{ fontSize: '2em', marginBottom: '10px' }}>
            <i className="fas fa-check-circle" style={{ color: '#10B981' }}></i>
          </div>
          <div style={{ fontSize: '1.1em', fontWeight: 'bold', color: '#10B981', marginBottom: '5px' }}>
            All Rules Passed
          </div>
          <div style={{ fontSize: '0.9em', color: 'var(--text-secondary)' }}>
            No failed rules found
          </div>
        </div>
      )}

      {/* Failed Rules */}
      {failedCount > 0 && (
        <div style={{
          background: 'var(--bg-secondary)',
          padding: '15px',
          borderRadius: '8px',
          marginBottom: '15px',
          borderLeft: '4px solid #EF4444'
        }}>
          <div 
            onClick={() => toggleSection('failed')}
            style={{
              cursor: 'pointer',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: expandedSection === 'failed' ? '15px' : '0'
            }}
          >
            <h4 style={{ margin: 0, color: '#EF4444', fontSize: '1.1em' }}>
              <i className="fas fa-times-circle"></i> Failed Rules ({failedCount})
            </h4>
            <i className={`fas fa-chevron-${expandedSection === 'failed' ? 'up' : 'down'}`}></i>
          </div>
          
          {expandedSection === 'failed' && (
            <div style={{ display: 'grid', gap: '10px', marginTop: '10px' }}>
              {failedRules.map((rule, index) => (
                <div key={index} style={{
                  background: 'var(--bg-tertiary)',
                  padding: '12px',
                  borderRadius: '6px',
                  borderLeft: '3px solid #EF4444'
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '8px' }}>
                    <div style={{ fontWeight: 'bold', color: 'var(--text-primary)' }}>
                      <span style={{
                        background: '#EF4444',
                        color: 'white',
                        padding: '3px 8px',
                        borderRadius: '4px',
                        fontSize: '0.8em',
                        marginRight: '8px'
                      }}>
                        {rule.rule_id}
                      </span>
                      {rule.rule_name}
                    </div>
                    <span style={{
                      background: '#EF4444',
                      color: 'white',
                      padding: '4px 10px',
                      borderRadius: '12px',
                      fontSize: '0.7em',
                      fontWeight: 'bold'
                    }}>
                      FAILED
                    </span>
                  </div>
                  {rule.details && (
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.9em' }}>
                      {rule.details}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}


    </div>
  );
};

export default RulesChecked;


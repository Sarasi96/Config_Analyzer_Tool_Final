import React from 'react';
import { useParams } from 'react-router-dom';
import ThemeToggle from '../components/ThemeToggle';

const FilesList = () => {
  const { sessionId } = useParams();

  return (
    <div>
      <ThemeToggle />
      
      <div className="container">
        <h1>Files List</h1>
        <p>Session ID: {sessionId}</p>
        <p>This feature is not yet implemented in React.</p>
      </div>
    </div>
  );
};

export default FilesList;


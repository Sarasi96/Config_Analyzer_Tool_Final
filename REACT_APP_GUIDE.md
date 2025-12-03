# IFS Configuration Analyzer - React Application Guide

## Overview

This is a full-stack web application for analyzing IFS configuration files (XML). The frontend is built with **React** and **Vite**, while the backend uses **Flask (Python)**.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
npm install
```

### 2. Start the Backend Server

```bash
# Run Flask backend on port 5004
python app.py
```

The backend will start at: `http://localhost:5004`

### 3. Start the Frontend Development Server

```bash
# Run Vite development server on port 3000
npm run dev
```

The frontend will start at: `http://localhost:3000`

### 4. Build for Production

```bash
# Build the React app
npm run build

# The built files will be in static/dist/
```

After building, the Flask backend will serve the React app from `/` route automatically.

## 📁 Project Structure

```
Config_Analyzer_Test/
├── src/                          # React source code
│   ├── components/               # Reusable React components
│   │   ├── ThemeToggle.jsx      # Dark/Light mode toggle
│   │   └── RulesChecked.jsx     # Rules validation display
│   ├── contexts/                 # React Context providers
│   │   ├── AuthContext.jsx      # Authentication state
│   │   └── ThemeContext.jsx     # Theme state (dark/light)
│   ├── pages/                    # Page components (routes)
│   │   ├── Index.jsx            # Main upload/analysis page
│   │   ├── Login.jsx            # Login page
│   │   ├── Register.jsx         # Registration page
│   │   ├── Admin.jsx            # Admin panel
│   │   ├── Profile.jsx          # User profile
│   │   ├── Rules.jsx            # Rules manager
│   │   ├── Report.jsx           # Analysis report
│   │   └── FilesList.jsx        # Files list viewer
│   ├── styles/                   # CSS files
│   │   ├── global.css           # Global styles & theme
│   │   ├── Index.css            # Main page styles
│   │   ├── Login.css            # Login/Register styles
│   │   ├── Admin.css            # Admin panel styles
│   │   ├── Profile.css          # Profile page styles
│   │   ├── Report.css           # Report page styles
│   │   └── Rules.css            # Rules manager styles
│   ├── App.jsx                   # Main app component with routing
│   └── main.jsx                  # React app entry point
├── static/dist/                  # Production build output
├── templates/                    # Flask templates (legacy)
├── knowledge_base/               # IFS rules & knowledge base
├── app.py                        # Flask backend server
├── auth.py                       # Authentication logic
├── ifs_xml_analyzer.py          # XML analysis engine
├── report_generator.py          # Report generation
├── index.html                    # HTML entry point
├── vite.config.js               # Vite configuration
├── package.json                 # Node.js dependencies
└── requirements.txt             # Python dependencies
```

## 🎯 Features

### 1. **User Authentication**
- Login/Register with username and password
- Role-based access (Admin and User roles)
- Session management

### 2. **Configuration Analysis**
- Upload ZIP files containing XML configuration files
- Automatic extraction and analysis
- Real-time progress tracking
- Comprehensive analysis reports

### 3. **Rules Management**
- View all IFS configuration rules
- Search and filter rules by category and severity
- Admin: Add, edit, delete rules
- AI-powered rule refinement and validation

### 4. **Admin Panel**
- User management (create, edit, delete users)
- Session management (view and revoke sessions)
- System statistics
- Role assignment

### 5. **Dark/Light Theme**
- Toggle between dark and light modes
- Persistent theme preference (localStorage)
- Smooth transitions

## 🔐 Default Credentials

### Admin Account
- **Username:** `admin`
- **Password:** `admin123`

### Regular User Account
- **Username:** `user`
- **Password:** `user123`

## 🛠️ Technology Stack

### Frontend
- **React 18** - UI library
- **React Router 6** - Client-side routing
- **Axios** - HTTP client
- **Vite** - Build tool and dev server
- **CSS3** - Styling with CSS variables for theming
- **Font Awesome** - Icons

### Backend
- **Flask** - Python web framework
- **SQLite** - User and session database
- **XML Parser** - Configuration file analysis
- **YAML** - Rules storage

## 📡 API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout
- `GET /api/current-user` - Get current user info

### Analysis
- `POST /analyze-zip` - Upload and analyze ZIP file
- `POST /analyze-file` - Analyze single XML file
- `GET /report` - Get analysis report

### Rules Management
- `GET /api/rules` - Get all rules
- `POST /api/rules` - Create new rule (admin)
- `PUT /api/rules/:id` - Update rule (admin)
- `DELETE /api/rules/:id` - Delete rule (admin)

### Admin Panel
- `GET /api/admin/users` - List all users
- `POST /api/admin/users` - Create user
- `PUT /api/admin/users/:id` - Update user
- `DELETE /api/admin/users/:id` - Delete user
- `GET /api/admin/sessions` - List active sessions
- `DELETE /api/admin/sessions/:token` - Revoke session
- `GET /api/admin/stats` - Get system statistics

## 🎨 Theming

The app supports dark and light themes using CSS variables. The theme preference is stored in localStorage and persists across sessions.

### Theme Variables
Located in `src/styles/global.css`:
- Light theme: `:root { ... }`
- Dark theme: `[data-theme="dark"] { ... }`

## 🧪 Development

### Hot Module Replacement (HMR)
Vite provides fast HMR for instant updates during development.

### Proxy Configuration
Vite is configured to proxy API requests to the Flask backend:
```javascript
// vite.config.js
proxy: {
  '/api': 'http://localhost:5004',
  '/login': 'http://localhost:5004',
  '/register': 'http://localhost:5004',
  // ... more routes
}
```

## 📦 Building for Production

1. Build the React app:
```bash
npm run build
```

2. The built files are placed in `static/dist/`

3. Flask will automatically serve the React app from the root route

4. Start Flask:
```bash
python app.py
```

5. Access the full app at `http://localhost:5004`

## 🔧 Configuration

### Backend Configuration
Edit `app.py`:
- Change `SECRET_KEY` for production
- Modify `MAX_CONTENT_LENGTH` for file upload limits
- Update database paths if needed

### Frontend Configuration
Edit `vite.config.js`:
- Change dev server port (default: 3000)
- Modify proxy settings
- Update build output directory

## 📝 Notes

- The application requires both frontend and backend to be running in development
- In production, only the Flask backend needs to run (it serves the built React app)
- All analysis data is stored in memory during the session
- User data persists in `users.db` SQLite database
- Theme preference is stored in browser localStorage

## 🐛 Troubleshooting

### Build Error: "Could not resolve entry module index.html"
- Make sure `index.html` exists in the project root
- Solution provided: index.html has been created

### Port Already in Use
```bash
# Kill process on port 3000 (frontend)
npx kill-port 3000

# Kill process on port 5004 (backend)
npx kill-port 5004
```

### CORS Issues
- Make sure Vite proxy is configured correctly
- Check Flask CORS settings if needed

## 📄 License

This project is for internal use.

## 👨‍💻 Support

For issues or questions, please contact the development team.


# Stranger Things Career Coach 🔮

A multiverse-inspired career guidance system with AI-powered analysis, built with Flask and React.

## 🌟 Features

- **Parallel Realities**: Create and manage multiple career paths
- **Reality Forking**: Branch your career paths to explore alternatives
- **AI Analysis**: Get AI-powered career guidance using Groq's Llama 3.3
- **Reality Comparison**: Compare different career paths side-by-side
- **Stranger Things Theme**: Immersive 1980s UI with dramatic effects

## 🚀 Quick Start

### Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the Flask server
python app.py
```

### Frontend Setup
```bash
# Install Node dependencies
npm install

# Run the development server
npm run dev
```

### Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

## 🔑 Environment Variables

Create a `.env` file with:
```
GROQ_API_KEY=your_groq_api_key_here
JWT_SECRET=your_secret_key_here
```

## 📁 Project Structure

```
├── app.py              # Flask backend
├── db_manager.py       # Database utilities
├── src/
│   ├── App.jsx         # Main React component
│   ├── App.css         # Stranger Things styling
│   └── main.jsx        # React entry point
├── public/
│   └── hawkins-bg.jpg  # Background image
└── requirements.txt    # Python dependencies
```

## 🎨 UI Features

- **Stranger Things Background**: Authentic Hawkins road scene
- **AI Analysis Panel**: Dedicated section for AI insights
- **Reality Cards**: Visual career path management
- **Comparison View**: Side-by-side path analysis

## 🛠️ Technologies

- **Backend**: Flask, SQLAlchemy, Flask-JWT-Extended
- **Frontend**: React, Vite
- **AI**: Groq API (Llama 3.3)
- **Database**: SQLite (local) / MySQL (production)

## 📝 License

MIT License

## 👤 Author

Anurag Chowdhury

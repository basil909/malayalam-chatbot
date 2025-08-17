# VAKYAM AI - Malayalam Learning Chatbot

A production-ready AI-powered chatbot for learning Malayalam, built with Flask, Rasa, and modern ML models.

## 🚀 Features

- **Natural Language Understanding**: Advanced AI that understands context and nuances in Malayalam
- **Real-time Translation**: Bidirectional English-Malayalam translation with pronunciation guides
- **Interactive Learning**: Quizzes, exercises, and conversational practice
- **Cultural Context**: Learn about Kerala's culture alongside the language
- **Production Ready**: Comprehensive error handling, logging, and monitoring

## 🛠️ Technology Stack

- **Backend**: Flask, Python 3.11+
- **AI/ML**: Rasa, Transformers, PyTorch
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Translation**: Helsinki-NLP models, Google Translate API
- **Deployment**: Docker, Nginx, Gunicorn

## 📋 Prerequisites

- Python 3.11 or higher
- Node.js 16+ (for frontend assets)
- Docker and Docker Compose (for containerized deployment)
- At least 4GB RAM (for ML models)
- 10GB free disk space (for model cache)

## 🔧 Installation

### Option 1: Quick Start (Recommended)

**Windows:**
```cmd
# Run the setup script
setup.bat

# Start the application
venv\Scripts\activate.bat
python start.py
```

**Linux/Mac:**
```bash
# Make setup script executable and run
chmod +x setup.sh
./setup.sh

# Start the application
source venv/bin/activate
python start.py
```

### Option 2: Manual Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd vakyam-ai
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate.bat
   # Linux/Mac: source venv/bin/activate
   ```

3. **Install compatible dependencies**
   ```bash
   pip install "numpy<2.0.0"  # Fix NumPy compatibility
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start the application**
   ```bash
   python start.py
   ```

### Option 3: With Rasa (Full Functionality)

For complete Malayalam learning features:

```bash
# Terminal 1: Start Rasa server
rasa run --enable-api --cors "*"

# Terminal 2: Start Rasa actions
rasa run actions

# Terminal 3: Start Flask app
python start.py
```

### Option 2: Docker Deployment

1. **Clone and configure**
   ```bash
   git clone <repository-url>
   cd vakyam-ai
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. **Build and run**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Main app: http://localhost:3000
   - Health check: http://localhost:3000/health

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | `development` |
| `SECRET_KEY` | Flask secret key | `dev-key-change-in-production` |
| `RASA_API_URL` | Rasa server URL | `http://localhost:5005` |
| `HF_HOME` | Hugging Face cache directory | `.cache/huggingface` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `RATE_LIMIT_PER_MINUTE` | API rate limit | `60` |

### Production Configuration

For production deployment:

1. **Set secure environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY="your-secure-secret-key"
   export FLASK_DEBUG=False
   ```

2. **Configure SSL** (recommended)
   - Update `nginx.conf` with your SSL certificates
   - Enable HTTPS redirect

3. **Set up monitoring**
   - Use `/health` endpoint for health checks
   - Monitor logs in `logs/` directory

## 🔍 API Endpoints

### Core Endpoints

- `GET /` - Main entry page
- `GET /chat` - Chat interface
- `POST /send_message` - Send message to chatbot
- `GET /health` - Health check endpoint

### Health Check Response

```json
{
  "status": "healthy",
  "timestamp": 1640995200,
  "services": {
    "flask": "healthy",
    "rasa": "healthy"
  },
  "version": "1.0.0"
}
```

## 🧪 Testing

Run tests with:

```bash
# Basic import test
python -c "import app; print('App imports successfully')"

# Health check test
curl http://localhost:3000/health

# Chat functionality test
curl -X POST http://localhost:3000/send_message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello"}'
```

## 📊 Monitoring and Logging

### Logs

- Application logs: `logs/app.log`
- Access logs: Available through nginx
- Error tracking: Structured logging with timestamps

### Metrics

- Health check endpoint for uptime monitoring
- Request/response logging
- Error rate tracking

## 🔒 Security Features

- **Input Validation**: All user inputs are sanitized
- **Rate Limiting**: API endpoints have rate limits
- **Security Headers**: CSRF, XSS, and other security headers
- **HTTPS Support**: SSL/TLS configuration ready
- **Non-root Container**: Docker runs as non-privileged user

## 🚀 Performance Optimization

- **Model Caching**: ML models are cached for faster responses
- **Request Pooling**: Connection pooling for external APIs
- **Static File Caching**: Nginx serves static files with caching
- **Gzip Compression**: Response compression enabled

## 🐛 Troubleshooting

### Common Issues

1. **NumPy Compatibility Error**
   ```bash
   # Fix NumPy version conflict
   pip uninstall numpy
   pip install "numpy<2.0.0"
   pip install -r requirements.txt
   ```

2. **Rasa Connection Error**
   ```bash
   # Check if Rasa is running
   curl http://localhost:5005/status
   
   # Restart Rasa server
   rasa run --enable-api --cors "*"
   ```

3. **Model Loading Issues**
   ```bash
   # Clear cache and re-download
   rm -rf .cache/huggingface
   python download_nltk_data.py
   ```

4. **Port Already in Use**
   ```bash
   # Windows: Find and kill process
   netstat -ano | findstr :3000
   taskkill /PID <PID> /F
   
   # Linux/Mac: Find and kill process
   lsof -ti:3000 | xargs kill -9
   ```

5. **Import Errors**
   ```bash
   # Test basic functionality without ML dependencies
   python test_basic.py
   
   # If that works, the issue is with ML libraries
   pip install --upgrade transformers torch
   ```

### Debug Mode

Enable debug logging:

```bash
export LOG_LEVEL=DEBUG
python app.py
```

## 📝 Development

### Code Structure

```
vakyam-ai/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── actions/              # Rasa custom actions
├── templates/            # HTML templates
├── static/              # Static assets
├── data/                # Rasa training data
├── models/              # Trained Rasa models
├── logs/                # Application logs
└── .cache/              # Model cache
```

### Adding New Features

1. **New Rasa Actions**: Add to `actions/actions.py`
2. **New Routes**: Add to `app.py`
3. **Frontend Changes**: Modify templates in `templates/`
4. **Configuration**: Update `config.py` and `.env.example`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Check the troubleshooting section above
- Review logs in `logs/app.log`
- Use the health check endpoint to verify service status
- Check Docker container logs: `docker-compose logs`

## 🔄 Updates and Maintenance

### Regular Maintenance

1. **Update Dependencies**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Clear Cache**
   ```bash
   rm -rf .cache/huggingface/*
   ```

3. **Backup Data**
   ```bash
   tar -czf backup-$(date +%Y%m%d).tar.gz data/ models/
   ```

### Version Updates

Check for updates to:
- Rasa framework
- ML models
- Security patches
- Dependencies

---

**VAKYAM AI** - Empowering Malayalam learning through AI technology.
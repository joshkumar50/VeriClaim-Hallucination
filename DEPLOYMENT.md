# Deployment Guide

## Local Development

See [QUICKSTART.md](QUICKSTART.md) for local setup instructions.

## Production Deployment

### Backend Deployment

#### Option 1: Traditional Server (VPS/Cloud)

1. **Server Setup**:
   ```bash
   # Install Python 3.8+
   sudo apt update
   sudo apt install python3.8 python3-pip python3-venv
   
   # Clone repository
   git clone <your-repo>
   cd hallucination-verifier/backend
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Environment Configuration**:
   ```bash
   # Create .env file
   nano .env
   # Add:
   GEMINI_API_KEY=your_key_here
   PORT=8000
   ```

3. **Run with Gunicorn** (recommended for production):
   ```bash
   pip install gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
   ```

4. **Or use systemd service**:
   ```bash
   # Create /etc/systemd/system/hallucination-verifier.service
   [Unit]
   Description=Hallucination Verifier API
   After=network.target
   
   [Service]
   User=www-data
   WorkingDirectory=/path/to/backend
   Environment="PATH=/path/to/backend/venv/bin"
   ExecStart=/path/to/backend/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
   
   [Install]
   WantedBy=multi-user.target
   ```

#### Option 2: Docker

1. **Create Dockerfile**:
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 8000
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Build and Run**:
   ```bash
   docker build -t hallucination-verifier-backend .
   docker run -p 8000:8000 --env-file .env hallucination-verifier-backend
   ```

#### Option 3: Cloud Platforms

**Heroku**:
```bash
# Add Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
heroku create
heroku config:set GEMINI_API_KEY=your_key
git push heroku main
```

**Railway/Render/Fly.io**:
- Set environment variables in platform dashboard
- Connect GitHub repository
- Platform will auto-detect Python and deploy

### Frontend Deployment

#### Option 1: Static Hosting

1. **Build**:
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy build/ directory** to:
   - Netlify
   - Vercel
   - GitHub Pages
   - AWS S3 + CloudFront
   - Any static hosting service

3. **Set Environment Variable**:
   - `REACT_APP_API_URL`: Your backend API URL

#### Option 2: Same Server as Backend

1. **Build**:
   ```bash
   cd frontend
   npm run build
   ```

2. **Serve with Nginx**:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # Frontend
       location / {
           root /path/to/frontend/build;
           try_files $uri $uri/ /index.html;
       }
       
       # Backend API
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

#### Option 3: Docker

1. **Create Dockerfile**:
   ```dockerfile
   FROM node:16-alpine as build
   WORKDIR /app
   COPY package*.json ./
   RUN npm install
   COPY . .
   RUN npm run build
   
   FROM nginx:alpine
   COPY --from=build /app/build /usr/share/nginx/html
   EXPOSE 80
   CMD ["nginx", "-g", "daemon off;"]
   ```

2. **Build and Run**:
   ```bash
   docker build -t hallucination-verifier-frontend .
   docker run -p 80:80 hallucination-verifier-frontend
   ```

## Environment Variables

### Backend
- `GEMINI_API_KEY`: Required - Your Google Gemini API key
- `PORT`: Optional - Server port (default: 8000)

### Frontend
- `REACT_APP_API_URL`: Optional - Backend API URL (default: http://localhost:8000)

## Security Checklist

- [ ] API keys stored in environment variables (never in code)
- [ ] CORS configured for production (restrict origins)
- [ ] HTTPS enabled for production
- [ ] Rate limiting configured (if needed)
- [ ] Input validation enabled
- [ ] Error messages don't expose sensitive information

## Monitoring

### Health Checks
- Backend: `GET /health`
- Frontend: Check if page loads

### Logging
- Backend logs to stdout (capture with systemd/journald)
- Frontend errors logged to browser console

### Performance
- Monitor API response times
- Track API rate limit usage
- Monitor cache hit rates

## Scaling Considerations

1. **Backend**:
   - Use multiple Gunicorn workers
   - Add Redis for distributed caching
   - Consider load balancer for multiple instances

2. **Frontend**:
   - CDN for static assets
   - Caching headers configured
   - Optimize bundle size

## Troubleshooting

### Backend won't start
- Check Python version: `python --version`
- Verify dependencies: `pip list`
- Check environment variables: `env | grep GEMINI`
- Review logs for errors

### Frontend can't connect to backend
- Verify backend is running
- Check CORS configuration
- Verify `REACT_APP_API_URL` is correct
- Check browser console for errors

### API rate limits
- System includes built-in rate limiting
- Consider upgrading API tier for production
- Implement request queuing if needed

---

For local development, see [QUICKSTART.md](QUICKSTART.md)


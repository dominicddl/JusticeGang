# GitHub Webhook Setup Guide

This guide will help you set up GitHub webhooks to automatically trigger compliance analysis when pull requests are created.

## 🚀 Quick Setup

### 1. Backend Configuration

1. **Set up environment variables** in `backend_python/.env`:
   ```bash
   cp backend_python/env.example backend_python/.env
   ```

2. **Configure required variables**:
   ```env
   # Required for GitHub integration
   GITHUB_TOKEN=ghp_your_personal_access_token_here
   GITHUB_WEBHOOK_SECRET=your_secure_webhook_secret_here
   
   # Required for OpenAI analysis
   OPENAI_API_KEY=sk-your_openai_api_key_here
   
   # Required for Supabase database
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_ANON_KEY=your_anon_key_here
   SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
   ```

### 2. GitHub Repository Setup

#### Option A: Using GitHub Actions (Recommended)

1. **Copy the workflow file** (already created):
   - File: `.github/workflows/compliance-analysis.yml`
   - This file is already in your repository

2. **Set up repository secrets**:
   Go to your GitHub repository → Settings → Secrets and variables → Actions

   Add these secrets:
   ```
   JUSTICE_GANG_API_URL=https://your-backend-domain.com
   JUSTICE_GANG_API_KEY=your_api_key_here
   JUSTICE_GANG_USER_ID=your_user_uuid_here
   ```

   For local testing:
   ```
   JUSTICE_GANG_API_URL=http://your-ngrok-url.ngrok.io
   ```

#### Option B: Direct Webhook (Alternative)

1. **Go to your repository settings**:
   - Repository → Settings → Webhooks → Add webhook

2. **Configure webhook**:
   - **Payload URL**: `https://your-backend-domain.com/api/github/webhook`
   - **Content type**: `application/json`
   - **Secret**: Use the same value as `GITHUB_WEBHOOK_SECRET` in your `.env`
   - **Events**: Select "Pull requests"

### 3. Local Development Setup

For testing locally, you'll need to expose your local backend to the internet:

1. **Install ngrok** (if not already installed):
   ```bash
   # macOS
   brew install ngrok
   
   # Or download from https://ngrok.com/
   ```

2. **Start your backend**:
   ```bash
   pnpm backend:dev
   ```

3. **Expose backend with ngrok**:
   ```bash
   ngrok http 8000
   ```

4. **Update GitHub secrets** with your ngrok URL:
   ```
   JUSTICE_GANG_API_URL=https://your-random-id.ngrok.io
   ```

## 🔄 How It Works

### Flow Overview:
1. **Developer creates PR** → GitHub detects changes
2. **GitHub Action triggers** → Analyzes changed files
3. **Action calls backend** → `POST /api/github/analyse-pr`
4. **Backend processes code** → AI analysis starts
5. **Results stored** → Supabase `code_features` table
6. **Frontend displays** → Real-time updates via polling

### GitHub Action Details:
- **Triggers**: PR opened, synchronized, or reopened
- **File filtering**: Only analyzes code files (`.py`, `.js`, `.ts`, etc.)
- **API call**: Sends PR data to your backend
- **PR comment**: Adds status comment to the PR

## 🧪 Testing

### 1. Test Repository Setup

Create a test repository or use an existing one:

```bash
# Create a simple test file
echo "def process_user_data(user_location, personal_info):" > test_feature.py
echo "    # This function processes user location data" >> test_feature.py
echo "    return personal_info" >> test_feature.py

# Commit and create PR
git add test_feature.py
git commit -m "Add user data processing feature"
git push origin feature/test-compliance
```

### 2. Verify the Flow

1. **Create a PR** with the test file
2. **Check GitHub Actions** tab for workflow execution
3. **Verify backend logs** for incoming requests
4. **Check frontend** at `http://localhost:3000/reviews` for new analysis

### 3. Expected Results

- ✅ GitHub Action completes successfully
- ✅ Backend receives and processes the request
- ✅ New entry appears in Compliance Reviews page
- ✅ PR gets a comment with analysis status

## 🔧 Troubleshooting

### Common Issues:

1. **GitHub Action fails**:
   - Check repository secrets are set correctly
   - Verify backend URL is accessible
   - Check backend logs for errors

2. **Backend not receiving requests**:
   - Ensure ngrok is running and URL is correct
   - Check firewall settings
   - Verify webhook secret matches

3. **Analysis not appearing in frontend**:
   - Check backend database connection
   - Verify Supabase credentials
   - Check browser network tab for API errors

### Debug Commands:

```bash
# Check backend health
curl http://localhost:8000/api/health/

# Test GitHub endpoint directly
curl -X POST http://localhost:8000/api/github/analyse-pr \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-id",
    "github_username": "your-username",
    "github_repository": "your-repo",
    "pr_number": 1
  }'

# Check frontend API call
curl http://localhost:8000/api/github/features/test-user-id
```

## 🚀 Production Deployment

For production deployment:

1. **Deploy backend** to a cloud service (Vercel, Railway, etc.)
2. **Update GitHub secrets** with production URLs
3. **Configure domain** and SSL certificates
4. **Set up monitoring** and logging
5. **Test with real repositories**

## 📝 Next Steps

After setup is complete:
1. Test with various code changes
2. Monitor analysis accuracy
3. Fine-tune compliance rules
4. Set up alerts for critical compliance issues
5. Integrate with your existing CI/CD pipeline

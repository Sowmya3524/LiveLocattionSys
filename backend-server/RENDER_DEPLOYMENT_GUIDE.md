# 🚀 Render Deployment Guide for Live Location Tracker Backend

This guide will help you deploy the Live Location Tracker backend to Render.

---

## 📁 Files Required for Deployment

Make sure you have these files in your `backend-server` folder:

| File | Purpose |
|------|---------|
| `app.py` | Main Python server file |
| `requirements.txt` | Python dependencies |
| `Procfile` | Tells Render how to run the app |
| `render.yaml` | Optional: Blueprint configuration |

---

## 🔴 Method 1: Deploy via GitHub (Recommended)

### Step 1: Create GitHub Repository

1. Go to [github.com](https://github.com) and sign in
2. Click the **+** button → **New repository**
3. Name it: `live-location-backend`
4. Keep it **Public** or **Private**
5. Click **Create repository**

### Step 2: Push Code to GitHub

Open **Command Prompt** or **PowerShell** and run:

```bash
# Navigate to backend folder
cd "c:\Raam Groups - Intern\Live location sys\backend-server"

# Initialize Git (if not already)
git init

# Add all files
git add app.py requirements.txt Procfile render.yaml

# Commit
git commit -m "Ready for Render deployment"

# Add your GitHub repo (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/live-location-backend.git

# Push to GitHub
git branch -M main
git push -u origin main
```

> **Note:** You may be asked to sign in to GitHub. Use your GitHub username and a Personal Access Token (not password).

### Step 3: Deploy on Render

1. Go to **[render.com](https://render.com)**
2. Click **"Get Started for Free"** and sign up (can use GitHub to sign in)
3. Once logged in, click **"New +"** → **"Web Service"**
4. Click **"Connect a repository"** → Connect your **GitHub account**
5. Select your **live-location-backend** repository
6. Fill in the deployment settings:

| Setting | Value |
|---------|-------|
| **Name** | `live-location-tracker` |
| **Region** | Choose closest to you (e.g., Singapore) |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Instance Type** | `Free` |

7. Click **"Create Web Service"**
8. Wait 2-5 minutes for deployment to complete

### Step 4: Get Your URL

Once deployed, you'll get a URL like:
```
https://live-location-tracker.onrender.com
```

Test it by visiting the URL in your browser. You should see:
```json
{
  "message": "Live Location Tracker Backend API",
  "version": "2.0.0",
  "database": "Supabase",
  "host": "Render"
}
```

---

## 🟠 Method 2: Deploy Without GitHub (Manual)

If you don't want to use GitHub:

1. Go to [render.com](https://render.com) and sign in
2. Click **"New +"** → **"Web Service"**
3. Choose **"Deploy from a public Git repository"** and enter a Git URL
4. OR use **Render CLI** to deploy directly

---

## 🔧 Environment Variables (Optional but Recommended)

In Render dashboard, go to your service → **Environment**:

Add these variables:

| Key | Value |
|-----|-------|
| `SUPABASE_URL` | `https://oxgaqyezybcfosndsilz.supabase.co` |
| `SUPABASE_KEY` | `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` (your full key) |
| `JWT_SECRET` | `your-secure-secret-key` |

---

## 📱 After Deployment: Update Android App

### Step 1: Update the Server URL

Edit `android-app/app/src/main/java/com/livelocationtracker/network/RetrofitClient.kt`:

```kotlin
// Change this line:
private const val BASE_URL = "http://192.168.2.100:3000/"

// To your Render URL:
private const val BASE_URL = "https://live-location-tracker.onrender.com/"
```

### Step 2: Rebuild the App

1. In Android Studio: **Build → Clean Project**
2. Then: **Build → Rebuild Project**

### Step 3: Build APK for Sharing

1. **Build → Build Bundle(s) / APK(s) → Build APK(s)**
2. Wait for build to complete
3. Click **"locate"** link to find the APK file
4. APK location: `app/build/outputs/apk/debug/app-debug.apk`

### Step 4: Share the APK

Send the APK file to testers via:
- WhatsApp
- Email
- Google Drive
- Telegram

**Tester must:**
1. Enable **"Install from unknown sources"** in phone settings
2. Install the APK
3. Sign up with email and password
4. Grant location permissions

---

## ✅ Verify Everything Works

1. **Test Server:** Visit `https://YOUR-APP.onrender.com/api/health`
2. **Test Signup:** Use the app to create an account
3. **Test Login:** Login with created account
4. **Test Location:** Check Supabase dashboard for location updates

---

## ⚠️ Important Notes

1. **Free Tier Limitation:** Render free tier sleeps after 15 minutes of inactivity. First request after sleep takes ~30 seconds.

2. **Supabase Dashboard:** View your data at [supabase.com](https://supabase.com) → Your project → Table Editor

3. **Logs:** View server logs in Render dashboard → Your service → Logs

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| Build fails | Check `requirements.txt` has all dependencies |
| App can't connect | Make sure URL ends with `/` in RetrofitClient.kt |
| Login doesn't work | Clear app data on phone and try again |
| 503 error | Wait 30 seconds (free tier is waking up) |

---

## 📞 Support

If you face any issues, check:
1. Render logs for server errors
2. Android Logcat for app errors
3. Supabase dashboard for database issues

---

**Happy Deploying! 🎉**

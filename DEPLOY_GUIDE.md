# Deploy guide (Render backend + Vercel frontend)

Final result: ONE link (your Vercel link) that opens on any phone or laptop.

## Step 1 - Put the project on GitHub
1. Create a free account on github.com and make a NEW EMPTY repository (e.g. `car-price-prediction`).
2. Open a terminal inside this folder (`car-price-deploy`) and run:

    git init
    git add .
    git commit -m "first commit"
    git branch -M main
    git remote add origin https://github.com/YOUR-USERNAME/car-price-prediction.git
    git push -u origin main

   (The model file is ~29 MB. That is fine for git, but the GitHub website's
   "upload files" button only accepts files up to 25 MB, so use git or GitHub Desktop.)

## Step 2 - Deploy the backend on Render
1. render.com -> sign up with GitHub -> New + -> Web Service -> pick your repo.
2. Fill in:
   - Root Directory : backend
   - Runtime        : Python 3
   - Build Command  : pip install -r requirements.txt
   - Start Command  : gunicorn app:app --workers 1 --threads 2 --timeout 120
   - Instance Type  : Free
   - Environment Variable: PYTHON_VERSION = 3.12.3
3. Click Deploy. When it says "Live", copy the address, e.g. https://car-price-api.onrender.com
4. Open that address in a browser. You should see: {"service":"car-price-api","status":"ok"}

## Step 3 - Tell the frontend where the backend is
Open `frontend/config.js` and replace the address:

    window.API_URL = "https://car-price-api.onrender.com";

Then run:

    git add .
    git commit -m "set backend url"
    git push

## Step 4 - Deploy the frontend on Vercel
1. vercel.com -> sign up with GitHub -> Add New -> Project -> import the same repo.
2. Fill in:
   - Root Directory   : frontend
   - Framework Preset : Other
   - Build Command    : (leave empty)
   - Output Directory : (leave empty)
3. Click Deploy. Vercel gives you a link like https://car-price-prediction.vercel.app
   THAT is the one link to share. Open it on your phone to test.

## Step 5 (optional, recommended) - Lock the API to your website
In Render -> your service -> Environment, add:

    ALLOWED_ORIGINS = https://car-price-prediction.vercel.app

(use your real Vercel link, no slash at the end). Render redeploys automatically.

## Good to know
- Render's free plan sleeps after ~15 minutes without visitors. The first
  prediction after a sleep can take about a minute; the page tells the user.
- Whenever you push a change to GitHub, Render and Vercel redeploy by themselves.
- To retrain the model: cd training, pip install -r requirements.txt, python train_model.py,
  then commit and push the new files in backend/ and frontend/options.js.

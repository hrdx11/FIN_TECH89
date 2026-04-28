# Deploying FIN_Tech to Vercel

Since `FIN_Tech` is a monorepo containing both a frontend UI and a complex stateful Python/Memgraph backend, **only the frontend can be deployed to Vercel.**

Follow these steps to deploy your live FraudLens Dashboard to Vercel.

## Step 1: Push Your Code to GitHub
Ensure all your latest changes are pushed to your public repository (`https://github.com/hrdx11/FIN_TECH89.git`).

## Step 2: Import the Project in Vercel
1. Log in to your [Vercel Dashboard](https://vercel.com/dashboard).
2. Click **Add New...** and select **Project**.
3. Locate `FIN_TECH89` in your list of GitHub repositories and click **Import**.

## Step 3: Configure the Root Directory (Critical)
Because this is a monorepo and the Vercel app lives inside the `frontend` folder, you must tell Vercel where to look:
1. Under the **Configure Project** section, look for **Root Directory**.
2. Click **Edit**.
3. Select the `frontend` directory from the dropdown.
4. Click **Save**. Vercel will automatically detect that you are using **Vite**.

## Step 4: Configure Environment Variables
Your frontend makes requests to your backend via the `VITE_API_BASE_URL` environment variable. By default, it points to `http://localhost:8000`, which will not work once deployed to the cloud.

1. Expand the **Environment Variables** section.
2. Add a new variable:
   - **Name**: `VITE_API_BASE_URL`
   - **Value**: The public URL of your hosted backend (e.g., `https://api.yourdomain.com`).
   - *(Note: If you do not have the backend deployed to a cloud server yet, you can leave this blank for now, but API calls on the live Vercel site will fail until you provide a live backend URL).*

## Step 5: Deploy
1. Click the **Deploy** button.
2. Vercel will run `npm install` and `npm run build` using the configuration provided in `frontend/vercel.json`.
3. Once the build finishes, Vercel will provide you with a live, secure `https://` URL where your FraudLens dashboard is hosted!

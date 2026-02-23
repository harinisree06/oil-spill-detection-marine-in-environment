# Push This Project to GitHub

Follow these steps to put your Oil Spill Detection project on GitHub.

---

## Step 1: Create a new repository on GitHub

1. Go to **https://github.com** and sign in.
2. Click the **+** (top right) → **New repository**.
3. Fill in:
   - **Repository name:** `oil-spill-detection` (or any name you like)
   - **Description:** (optional) e.g. "Automated oil spill detection using AIS and satellite data"
   - **Public**
   - **Do NOT** check "Add a README" (you already have one)
4. Click **Create repository**.

---

## Step 2: Initialize Git in your project (if not already)

Open **PowerShell** or **Command Prompt** and run:

```powershell
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"

git init
```

---

## Step 3: Add files and commit

```powershell
git add .
git status
git commit -m "Initial commit: Oil Spill Detection System with AIS and satellite pipeline"
```

---

## Step 4: Connect to GitHub and push

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub username and the repo name you created (e.g. `oil-spill-detection`).

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

**Example:**
```powershell
git remote add origin https://github.com/harinisree/oil-spill-detection.git
git push -u origin main
```

If GitHub asks for login, use:
- **Username:** your GitHub username  
- **Password:** a **Personal Access Token** (not your account password).  
  Create one: GitHub → Settings → Developer settings → Personal access tokens → Generate new token (with `repo` scope).

---

## Step 5: Verify

Open `https://github.com/YOUR_USERNAME/YOUR_REPO_NAME` in your browser. You should see your project files.

---

## Quick copy-paste (after creating the repo on GitHub)

```powershell
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
git init
git add .
git commit -m "Initial commit: Oil Spill Detection System"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` before running.

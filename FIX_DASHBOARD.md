# 🔧 Fix: Dashboard Not Loading

## Problem: "Site Cannot Be Reached"

This means the **web server is not running**. You need to start it first!

---

## ✅ Solution: Start the Web Server

### **Option 1: Double-Click Batch File** (Easiest)

1. Find `start_dashboard.bat` in your project folder
2. **Double-click it**
3. A terminal window will open
4. Wait for: `Running on http://127.0.0.1:5000`
5. Then open browser: **http://localhost:5000**

---

### **Option 2: Command Line**

Open **Command Prompt** or **PowerShell** and run:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python web/app.py
```

**Expected Output:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

**Then open:** http://localhost:5000

---

## 🚨 Common Issues

### **Issue 1: Port 5000 Already in Use**

**Error:** `Address already in use`

**Solution:**
```bash
# Option A: Kill process on port 5000
# Windows PowerShell:
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F

# Option B: Use different port
# Edit config/config.py, change port to 5001
```

---

### **Issue 2: Module Not Found**

**Error:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
```bash
pip install -r requirements-core.txt
```

---

### **Issue 3: Python Not Found**

**Error:** `'python' is not recognized`

**Solution:**
```bash
# Try:
py web/app.py

# Or:
python3 web/app.py
```

---

## 📋 Step-by-Step Checklist

- [ ] Open terminal/command prompt
- [ ] Navigate to project folder
- [ ] Run: `python web/app.py`
- [ ] See "Running on http://127.0.0.1:5000"
- [ ] Open browser: http://localhost:5000
- [ ] Dashboard loads!

---

## 🎯 Complete Startup Sequence

### **Terminal 1: Start Dashboard**
```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python web/app.py
```
**Keep this running!** Don't close it.

### **Terminal 2: Populate Dummy Data** (Optional)
```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python populate_dummy_data.py
```

### **Browser:**
Open: **http://localhost:5000**

---

## 💡 Tips

1. **Keep terminal open** - Dashboard runs in terminal
2. **Don't close terminal** - Closing stops the server
3. **Check terminal output** - Shows errors if any
4. **Use Ctrl+C** - To stop server when done

---

## 🔍 Verify Server is Running

**Signs server is running:**
- ✅ Terminal shows: `Running on http://127.0.0.1:5000`
- ✅ No error messages
- ✅ Terminal is "waiting" (not exited)

**If server stops:**
- ❌ Terminal closes
- ❌ Browser shows "cannot be reached"
- ❌ Need to restart server

---

## 🚀 Quick Fix

**Just run this:**

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python web/app.py
```

**Then open:** http://localhost:5000

**That's it!** 🎉

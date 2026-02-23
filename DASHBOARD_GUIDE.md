# 📊 Dashboard Guide - How to Use the Oil Spill Detection Dashboard

## Current Status: Empty Dashboard

You're seeing **all zeros** because **no detection has been run yet**. The dashboard is a **display tool** - it shows results AFTER processing.

---

## 🔄 How It Works

```
┌─────────────────┐         ┌──────────────────┐         ┌──────────────┐
│  AIS Data CSV   │  ────>  │  Run Detection   │  ────>  │  Dashboard   │
│  Satellite Img  │         │     Pipeline     │         │  Shows Data  │
└─────────────────┘         └──────────────────┘         └──────────────┘
     (Input)                      (Processing)              (Display)
```

**The dashboard doesn't detect - it DISPLAYS results!**

---

## ✅ To See Data on Dashboard:

### **Option 1: Run Detection Script** (Recommended)

**Open a NEW terminal** (keep dashboard running) and execute:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python detect_and_view.py
```

This will:
- ✅ Run detection automatically
- ✅ Process your AIS data
- ✅ Analyze satellite images (if available)
- ✅ Show summary
- ✅ Optionally open browser

**Then refresh your dashboard (F5)**

---

### **Option 2: Manual Detection**

```bash
# In a new terminal
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python run_detection.py
```

**Then refresh browser:** Press **F5** or **Ctrl+R**

---

## 📈 What Each Section Shows

### **Statistics Cards (Top)**

1. **Vessel Anomalies** (White)
   - Number of vessels with suspicious behavior
   - Updated after AIS processing

2. **Oil Spill Detections** (White)
   - Total satellite image analyses performed
   - Updated after satellite processing

3. **Confirmed Spills** (Red - Critical)
   - Actual oil spills detected
   - Only shows if spills found

4. **Pending Alerts** (White)
   - Number of alerts generated
   - Click to see details

---

### **Detection Map (Left Panel)**

**Before Detection:**
- Empty world map
- No markers

**After Detection:**
- **Blue markers** = Vessel anomalies
- **Red markers** = Confirmed oil spills
- **Green markers** = No spill detected
- Click markers for details

---

### **Recent Alerts (Right Panel)**

**Shows:**
- Alert type (anomaly/spill/critical)
- Severity level
- Message with details
- Timestamp

**Empty if:** No alerts generated yet

---

### **Recent Detections (Right Panel)**

**Shows:**
- Detection location (lat/lon)
- Confidence score
- Spill status (Yes/No)
- Number of patches analyzed
- Timestamp

**Empty if:** No detections yet

---

## 🔍 How to Compare Oil Spills

### **Method 1: View on Map**
1. Run detection
2. Refresh dashboard
3. Look for **red markers** on map
4. Click markers to see details

### **Method 2: Check Detection List**
1. Run detection
2. Refresh dashboard
3. Scroll "Recent Detections" sidebar
4. Look for items marked "SPILL DETECTED"

### **Method 3: Check Statistics**
1. Run detection
2. Refresh dashboard
3. Look at "Confirmed Spills" card (red)
4. Number shows total spills found

---

## 🎯 Step-by-Step: First Detection

### **Terminal 1: Start Dashboard** (Already Running ✓)
```bash
python web/app.py
```
Keep this running!

### **Terminal 2: Run Detection** (Do This Now!)
```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python detect_and_view.py
```

### **Browser: Refresh Dashboard**
1. Go to http://localhost:5000
2. Press **F5** to refresh
3. See updated data!

---

## 💡 Quick Tips

1. **Dashboard updates:** Refresh browser after running detection
2. **Two terminals:** Keep dashboard running, run detection in another
3. **Satellite images:** Add to `data/satellite/` for spill verification
4. **Map zoom:** Use +/- buttons to zoom in/out
5. **Marker details:** Click markers on map for information

---

## 🚨 Understanding Results

### **If "Vessel Anomalies" > 0:**
- ✅ AIS processing worked
- ✅ Suspicious vessels detected
- ⚠️ May need satellite verification

### **If "Confirmed Spills" > 0:**
- ✅ Full pipeline worked
- ✅ Actual spills detected
- 🚨 Check alerts for details

### **If Everything is 0:**
- ⚠️ Detection not run yet
- ⚠️ Or no anomalies/spills in data
- ✅ Run detection first!

---

## 🔄 Workflow Summary

```
1. Start Dashboard    →  python web/app.py
2. Run Detection     →  python detect_and_view.py
3. Refresh Browser   →  Press F5
4. View Results      →  Check map, stats, alerts
```

---

## ❓ FAQ

**Q: Why is everything zero?**
A: Detection hasn't been run yet. Run `python detect_and_view.py`

**Q: How do I add satellite images?**
A: Copy images to `data/satellite/` folder, then re-run detection

**Q: Dashboard shows zeros after detection?**
A: Refresh browser (F5) - dashboard doesn't auto-update

**Q: How to compare spills?**
A: After detection, check red markers on map or "Recent Detections" list

**Q: Can I run detection multiple times?**
A: Yes! Each run adds new results to database

---

**🎯 Action Required: Run detection to populate your dashboard!**

```bash
python detect_and_view.py
```

Then refresh your browser! 🚀

# 🔍 How to Detect and Compare Oil Spills

## Why Your Dashboard Shows Zeros

The dashboard you're seeing is **just a display** - it shows results AFTER you run detection. Right now it's empty because:
- ❌ No detection has been run yet
- ❌ No AIS data has been processed
- ❌ No satellite images analyzed

---

## 🎯 Step-by-Step: Detect Oil Spills

### **STEP 1: Run Detection Pipeline** (Required)

**Open a NEW terminal/command prompt** (keep the web dashboard running in the other one) and run:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python run_detection.py
```

**What this does:**
1. ✅ Reads your `ais_data.csv`
2. ✅ Detects vessel anomalies (suspicious behavior)
3. ✅ Processes satellite images (if available)
4. ✅ Classifies oil spills
5. ✅ Saves results to database
6. ✅ Generates alerts

**Expected Output:**
```
✓ Found AIS file: data/ais/ais_data.csv
⚠ No satellite images found (will still detect anomalies)
INFO: Processing AIS Data
INFO: Detected X anomaly records
INFO: Detection Complete - Summary
```

---

### **STEP 2: Refresh Your Dashboard**

After running detection:
1. Go back to your browser (http://localhost:5000)
2. **Refresh the page** (F5 or Ctrl+R)
3. You should now see:
   - ✅ Numbers in the stat cards (not zeros)
   - ✅ Markers on the map
   - ✅ Alerts and detections in the sidebar

---

### **STEP 3: Add Satellite Images for Oil Spill Verification** (Optional but Recommended)

To detect actual oil spills (not just anomalies), you need satellite images:

1. **Copy your satellite images** to:
   ```
   data\satellite\
   ```

2. **Supported formats:**
   - `.png`
   - `.jpg` / `.jpeg`
   - `.tif` / `.tiff`

3. **Re-run detection:**
   ```bash
   python run_detection.py
   ```

   Now it will:
   - Detect anomalies from AIS ✓
   - Analyze satellite images for spills ✓
   - Show confirmed spills on dashboard ✓

---

## 🔄 Complete Workflow

### **First Time Setup:**

```bash
# Terminal 1: Start web dashboard
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python web/app.py
# Keep this running, open browser to http://localhost:5000
```

```bash
# Terminal 2: Run detection
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python run_detection.py
```

Then refresh your browser!

---

## 📊 Understanding the Detection Process

### **Layer 1: AIS Anomaly Detection**
- Analyzes vessel behavior patterns
- Flags suspicious movements:
  - Sudden speed drops
  - Erratic course changes
  - Unexpected stops
- **Result:** Vessel anomalies detected

### **Layer 2: Satellite Oil Spill Verification**
- Takes anomaly locations
- Analyzes satellite images at those locations
- Extracts texture features (GLCM)
- Classifies as spill/no-spill
- **Result:** Confirmed oil spills

---

## 🗺️ What You'll See on Dashboard After Detection

### **Statistics Cards:**
- **Vessel Anomalies:** Number of suspicious vessels detected
- **Oil Spill Detections:** Total satellite analyses performed
- **Confirmed Spills:** Actual spills found (red card)
- **Pending Alerts:** Alerts generated

### **Map:**
- **Blue markers:** Vessel anomalies
- **Red markers:** Confirmed oil spills
- **Green markers:** No spill detected

### **Sidebar:**
- **Recent Alerts:** List of generated alerts
- **Recent Detections:** Details of each detection

---

## 🎬 Quick Test Run

Want to see it work immediately? Run this:

```bash
# In a new terminal
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python run_detection.py
```

Then refresh your browser dashboard!

---

## 💡 Tips

1. **Keep web dashboard running** - Don't close `python web/app.py`
2. **Run detection in separate terminal** - Detection and dashboard run independently
3. **Refresh browser after detection** - Dashboard updates when you refresh
4. **Add satellite images** - For full oil spill detection (not just anomalies)
5. **Check terminal output** - See detailed progress and results

---

## 🐛 Troubleshooting

### Dashboard still shows zeros after running detection?
- ✅ Make sure detection completed successfully (check terminal output)
- ✅ Refresh browser (F5)
- ✅ Check database file exists: `oil_spill_detection.db`

### No satellite images?
- ✅ System will still detect AIS anomalies
- ✅ Add images to `data/satellite/` and re-run detection
- ✅ Use images from your Kaggle dataset

### Detection errors?
- ✅ Check models are trained: `python train_models.py`
- ✅ Verify AIS CSV format is correct
- ✅ Check terminal for error messages

---

## 🚀 Next Steps

1. **Run detection:** `python run_detection.py`
2. **Refresh dashboard:** F5 in browser
3. **Add satellite images:** Copy to `data/satellite/`
4. **Re-run detection:** `python run_detection.py`
5. **View results:** Check dashboard for spills!

**Your dashboard is ready - now run detection to populate it with data!** 🎯

# 🚀 Complete Guide to Run Your Oil Spill Detection Project

## ✅ Project Status: **COMPLETE** ✓

All components are ready! Follow these steps to run your project.

---

## 📋 Prerequisites Checklist

- [x] ✅ All code files created
- [x] ✅ Dependencies installed (`pip install -r requirements-core.txt`)
- [ ] ⚠️ Models trained (do this first!)
- [x] ✅ AIS data CSV ready (`data/ais/ais_data.csv`)
- [ ] ⚠️ Satellite images (optional but recommended)

---

## 🎯 Step-by-Step Execution

### **STEP 1: Train the Machine Learning Models** (Required - First Time Only)

This trains both models needed for detection:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python train_models.py
```

**Expected Output:**
```
INFO: Training Anomaly Detection Model (Isolation Forest)
INFO: Training Oil Spill Classifier (SVM)
INFO: Models saved to data/models/
```

**Time:** 1-2 minutes

**What it does:**
- Trains Isolation Forest for vessel anomaly detection
- Trains SVM classifier for oil spill detection
- Saves models to `data/models/`

---

### **STEP 2: Run Detection with Your AIS Data**

#### Option A: Use Quick Run Script (Recommended)

```bash
python run_detection.py
```

This script automatically:
- Finds your `ais_data.csv`
- Detects vessel anomalies
- Processes satellite images (if available)
- Generates alerts
- Saves results to database

#### Option B: Use Main Script Directly

```bash
# With satellite image
python main.py --ais-file data/ais/ais_data.csv --satellite-image data/satellite/your_image.png

# Without satellite image (anomaly detection only)
python main.py --ais-file data/ais/ais_data.csv
```

**Expected Output:**
```
INFO: Processing AIS Data
INFO: Detected X anomaly records
INFO: Processing Satellite Imagery
INFO: Detection Complete - Summary
```

---

### **STEP 3: View Results in Web Dashboard**

Start the web interface:

```bash
python web/app.py
```

**Expected Output:**
```
 * Running on http://127.0.0.1:5000
```

Then open your browser and go to:
**http://localhost:5000**

**What you'll see:**
- 📊 Statistics dashboard (anomalies, detections, alerts)
- 🗺️ Interactive map with vessel locations
- 🚨 Recent alerts
- 📈 Detection history

---

## 🎬 Complete Run Sequence (Copy-Paste Ready)

```bash
# Navigate to project directory
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"

# Step 1: Train models (first time only)
python train_models.py

# Step 2: Run detection
python run_detection.py

# Step 3: Start web dashboard (in a new terminal)
python web/app.py
```

Then open: **http://localhost:5000**

---

## 📊 What Each Component Does

### 1. **AIS Anomaly Detection**
- Analyzes vessel behavior patterns
- Flags suspicious movements (sudden stops, erratic turns)
- Uses Isolation Forest algorithm

### 2. **Satellite Oil Spill Verification**
- Processes SAR satellite images
- Extracts texture features (GLCM)
- Classifies patches as spill/no-spill
- Uses SVM classifier

### 3. **Alert System**
- Generates alerts for anomalies
- Creates critical alerts for confirmed spills
- Stores in database

### 4. **Web Dashboard**
- Real-time monitoring
- Interactive map visualization
- Alert management
- Historical data viewing

---

## 🔍 Verify Everything Works

### Check 1: Models Trained?
```bash
dir data\models
```
Should show: `isolation_forest_model.pkl` and `svm_spill_classifier.pkl`

### Check 2: AIS Data Ready?
```bash
python -c "import pandas as pd; df = pd.read_csv('data/ais/ais_data.csv'); print(f'Rows: {len(df)}, Columns: {list(df.columns)}')"
```

### Check 3: Dependencies Installed?
```bash
python -c "import numpy, pandas, sklearn, cv2, flask; print('✓ All packages OK!')"
```

---

## 🐛 Troubleshooting

### Error: "Model not found"
**Solution:** Run `python train_models.py` first

### Error: "AIS file not found"
**Solution:** Check file is at `data/ais/ais_data.csv`

### Error: "No module named ..."
**Solution:** Install dependencies: `pip install -r requirements-core.txt`

### Web dashboard won't start
**Solution:** 
- Check port 5000 is free
- Try: `python web/app.py` (should show "Running on http://127.0.0.1:5000")

### No satellite images
**Solution:** This is OK! System will still detect anomalies. Add images to `data/satellite/` later.

---

## 📁 Project Structure Summary

```
Mini Project/
├── data/
│   ├── ais/
│   │   └── ais_data.csv          ← Your AIS data ✓
│   ├── satellite/                ← Put satellite images here
│   └── models/                   ← Models created after training
│       ├── isolation_forest_model.pkl
│       └── svm_spill_classifier.pkl
├── src/                          ← Core modules ✓
├── web/                          ← Web dashboard ✓
├── config/                       ← Configuration ✓
├── main.py                       ← Main script ✓
├── run_detection.py              ← Quick run script ✓
├── train_models.py              ← Training script ✓
└── web/app.py                   ← Web interface ✓
```

---

## 🎉 Success Indicators

You'll know everything is working when:

1. ✅ Models train without errors
2. ✅ Detection runs and shows summary
3. ✅ Web dashboard opens at http://localhost:5000
4. ✅ You see statistics and map on dashboard
5. ✅ Database file created: `oil_spill_detection.db`

---

## 🚀 Quick Start (3 Commands)

```bash
# 1. Train models
python train_models.py

# 2. Run detection  
python run_detection.py

# 3. View dashboard
python web/app.py
```

**Open browser:** http://localhost:5000

---

## 📝 Notes

- **First run:** Must train models first (`train_models.py`)
- **Satellite images:** Optional but recommended for full functionality
- **Database:** Created automatically, stores all results
- **Web dashboard:** Updates every 30 seconds automatically

---

**Your project is ready! Start with Step 1 (train models) and you're good to go!** 🎯

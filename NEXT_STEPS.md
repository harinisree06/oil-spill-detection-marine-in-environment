# Next Steps - Running Your Oil Spill Detection System

You have successfully added your AIS data CSV! Here's what to do next:

## ✅ Step 1: Train the Models (First Time Only)

Before running detection, you need to train the machine learning models:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python train_models.py
```

**Expected time**: 1-2 minutes

This will:
- Generate sample training data
- Train Isolation Forest for anomaly detection
- Train SVM classifier for oil spill detection
- Save models to `data/models/`

---

## ✅ Step 2: Run Detection with Your AIS Data

### Option A: Use the Quick Run Script (Recommended)

```bash
python run_detection.py
```

This script will:
- Automatically find your `ais_data.csv`
- Look for satellite images in `data/satellite/`
- Run the complete detection pipeline
- Show you a summary

### Option B: Use Main Script Directly

If you have satellite images:

```bash
python main.py --ais-file data/ais/ais_data.csv --satellite-image data/satellite/your_image.png
```

If you only have AIS data (no satellite images yet):

```bash
python main.py --ais-file data/ais/ais_data.csv
```

**Note**: The system will still detect AIS anomalies even without satellite images, but won't verify spills.

---

## ✅ Step 3: View Results in Web Dashboard

Start the web interface:

```bash
python web/app.py
```

Then open your browser to: **http://localhost:5000**

The dashboard will show:
- 📊 Statistics (anomalies, detections, alerts)
- 🗺️ Interactive map with vessel locations
- 🚨 Recent alerts
- 📈 Detection history

---

## 📋 Checklist

- [ ] Models trained (`python train_models.py`)
- [ ] AIS CSV file in `data/ais/ais_data.csv` ✅ (You've done this!)
- [ ] Satellite images in `data/satellite/` (optional but recommended)
- [ ] Run detection (`python run_detection.py`)
- [ ] View results (`python web/app.py`)

---

## 🔍 Verify Your AIS CSV Format

Your CSV should have these columns:
- `mmsi` - Vessel identifier
- `timestamp` - Date/time (format: YYYY-MM-DD HH:MM:SS)
- `latitude` - Latitude (-90 to 90)
- `longitude` - Longitude (-180 to 180)
- `sog` - Speed over ground (optional)
- `cog` - Course over ground (optional)
- `heading` - Vessel heading (optional)
- `draught` - Vessel draught (optional)

**Quick check**:
```bash
python -c "import pandas as pd; df = pd.read_csv('data/ais/ais_data.csv'); print(df.head()); print('\nColumns:', df.columns.tolist())"
```

---

## 🛠️ Troubleshooting

### Error: "Model not found"
**Solution**: Run `python train_models.py` first

### Error: "No module named ..."
**Solution**: Install dependencies: `pip install -r requirements.txt`

### Error: "AIS file not found"
**Solution**: Check the file path. It should be exactly: `data/ais/ais_data.csv`

### No satellite images found
**Solution**: This is OK! The system will still detect anomalies. Add satellite images later to verify spills.

---

## 📁 File Locations Summary

```
Mini Project/
├── data/
│   ├── ais/
│   │   └── ais_data.csv          ← Your AIS data (✅ Done!)
│   ├── satellite/                ← Put your satellite images here
│   │   └── image1.png
│   │   └── image2.tif
│   └── models/                   ← Models created after training
│       ├── isolation_forest_model.pkl
│       └── svm_spill_classifier.pkl
├── main.py                        ← Main detection script
├── run_detection.py              ← Quick run script (use this!)
├── train_models.py               ← Train models (run first)
└── web/
    └── app.py                    ← Web dashboard
```

---

## 🚀 Quick Start Commands

```bash
# 1. Train models (first time only)
python train_models.py

# 2. Run detection
python run_detection.py

# 3. View results
python web/app.py
```

Then open: **http://localhost:5000**

---

## 💡 Tips

1. **Satellite Images**: If you have satellite images from Kaggle, copy them to `data/satellite/` folder
2. **Study Area**: Change study area in `run_detection.py` if needed (mumbai or gulf_of_mexico)
3. **Database**: All results are saved to `oil_spill_detection.db` automatically
4. **Logs**: Check console output for detailed progress information

---

**Ready? Start with Step 1!** 🎯

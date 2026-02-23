# Quick Start Guide

Get up and running with the Oil Spill Detection System in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Train Models

```bash
python train_models.py
```

This will:
- Generate sample training data
- Train the Isolation Forest anomaly detector
- Train the SVM spill classifier
- Save models to `data/models/`

**Expected time**: 1-2 minutes

## Step 3: Run Example

```bash
python example_usage.py
```

This demonstrates the complete pipeline with sample data.

## Step 4: Start Web Dashboard (Optional)

```bash
python web/app.py
```

Open your browser to: `http://localhost:5000`

## Using Your Own Data

### AIS Data Format

Create a CSV file with these columns:
- `mmsi` - Vessel identifier
- `timestamp` - Date/time
- `latitude` - Latitude (-90 to 90)
- `longitude` - Longitude (-180 to 180)
- `sog` - Speed over ground (optional)
- `cog` - Course over ground (optional)
- `heading` - Vessel heading (optional)
- `draught` - Vessel draught (optional)

### Run Detection

```bash
python main.py --ais-file your_ais_data.csv --satellite-image your_image.tif
```

## Common Commands

```bash
# Train models
python train_models.py

# Run with sample data
python example_usage.py

# Run with your data
python main.py --ais-file data.csv --satellite-image image.tif

# Run for Gulf of Mexico
python main.py --ais-file data.csv --study-area gulf_of_mexico

# Start web interface
python web/app.py
```

## Troubleshooting

**Import errors?**
- Make sure you're in the project root directory
- Check that all dependencies are installed: `pip install -r requirements.txt`

**Model training fails?**
- Ensure you have enough disk space
- Check Python version (3.8+ required)

**Web interface won't start?**
- Check if port 5000 is available
- Try a different port: Edit `config/config.py` → `WEB_CONFIG["port"]`

## Next Steps

1. Read `SETUP.md` for detailed setup instructions
2. Read `PROJECT_SUMMARY.md` for architecture details
3. Check `README.md` for complete documentation
4. Modify `config/config.py` to customize settings

## Need Help?

- Check the logs for detailed error messages
- Review example code in `example_usage.py`
- See `PROJECT_SUMMARY.md` for technical details

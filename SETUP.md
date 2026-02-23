# Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation Steps

### 1. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Some packages may require additional system dependencies:
- **GDAL**: May require system-level installation. On Windows, consider using conda or pre-built wheels.
- **OpenCV**: Usually installs without issues via pip.

### 3. Set Up Environment Variables (Optional)

Create a `.env` file in the project root:

```
DATABASE_URL=sqlite:///oil_spill_detection.db
ALERT_WEBHOOK_URL=https://your-webhook-url.com
SATELLITE_API_KEY=your-api-key-if-needed
```

### 4. Train Models

Before running the detection system, train the machine learning models:

```bash
python train_models.py
```

This will:
- Generate sample AIS data
- Train the Isolation Forest anomaly detection model
- Train the SVM oil spill classifier
- Save models to `data/models/`

### 5. Run Example

Test the system with sample data:

```bash
python example_usage.py
```

### 6. Start Web Interface (Optional)

```bash
python web/app.py
```

Then open your browser to `http://localhost:5000`

## Data Format

### AIS Data CSV Format

Your AIS data CSV file should contain the following columns:

- `mmsi`: Maritime Mobile Service Identity (string)
- `timestamp`: Timestamp (datetime or ISO format string)
- `latitude`: Latitude (-90 to 90)
- `longitude`: Longitude (-180 to 180)
- `sog`: Speed Over Ground (0-50 knots, optional)
- `cog`: Course Over Ground (0-360 degrees, optional)
- `heading`: Vessel heading (0-360 degrees, optional)
- `draught`: Vessel draught in meters (optional)

Example:
```csv
mmsi,timestamp,latitude,longitude,sog,cog,heading,draught
123456789,2024-01-01 12:00:00,19.0760,72.8777,15.5,045,042,8.5
```

### Satellite Image Format

Supported formats:
- TIFF/TIF (recommended for SAR images)
- PNG
- JPEG
- Other formats supported by OpenCV

## Usage

### Command Line

```bash
# Basic usage
python main.py --ais-file data/ais/your_data.csv --satellite-image data/satellite/image.tif

# Specify study area
python main.py --ais-file data/ais/your_data.csv --study-area gulf_of_mexico
```

### Python API

```python
from main import OilSpillDetectionSystem

# Initialize system
system = OilSpillDetectionSystem(study_area="mumbai")

# Run detection
results = system.run(
    ais_file_path="data/ais/data.csv",
    satellite_image_path="data/satellite/image.tif"
)
```

## Troubleshooting

### Import Errors

If you encounter import errors, ensure you're running scripts from the project root directory:

```bash
cd "C:\Users\Harini Sree\OneDrive\Desktop\Mini Project"
python main.py --ais-file ...
```

### GDAL Installation Issues

If GDAL installation fails:
1. Try using conda: `conda install gdal`
2. Or download pre-built wheels from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#gdal

### Model Training Issues

If model training fails:
- Ensure you have sufficient memory
- Check that all dependencies are installed correctly
- Review log output for specific error messages

## Next Steps

1. Prepare your AIS data in the required format
2. Obtain satellite imagery for your study area
3. Train models on your specific data (optional, for better accuracy)
4. Run detection pipeline
5. Monitor results via web interface

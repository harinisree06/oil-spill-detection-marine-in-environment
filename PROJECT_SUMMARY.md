# Oil Spill Detection System - Project Summary

## Overview

This project implements an automated oil spill detection system that integrates AIS (Automatic Identification System) vessel tracking data with satellite remote sensing to enable early detection and reporting of oil spills at sea.

## Architecture

The system follows a **dual-layered detection approach**:

### Layer 1: AIS-Based Anomaly Detection
- **Input**: Real-time AIS vessel data (MMSI, position, speed, course, heading, draught)
- **Processing**: 
  - Data validation and cleaning
  - Feature engineering (speed changes, course changes, acceleration, etc.)
  - Normalization and scaling
- **Algorithm**: Isolation Forest (unsupervised anomaly detection)
- **Output**: Flagged vessels with anomalous behavior patterns

### Layer 2: Satellite-Based Oil Spill Verification
- **Input**: SAR (Synthetic Aperture Radar) satellite imagery for anomaly locations
- **Processing**:
  - Image preprocessing (denoising, contrast enhancement)
  - Patch extraction (64x64 pixel patches with 50% overlap)
  - Texture feature extraction using GLCM (Gray-Level Co-occurrence Matrix)
- **Algorithm**: Support Vector Machine (SVM) with RBF kernel
- **Output**: Binary classification (spill/no-spill) with confidence scores

## Project Structure

```
oil_spill_detection/
├── config/
│   ├── __init__.py
│   └── config.py              # Configuration settings
├── data/
│   ├── ais/                   # AIS data storage
│   ├── satellite/             # Satellite imagery storage
│   └── models/                # Trained ML models
├── src/
│   ├── __init__.py
│   ├── ais_processor.py      # AIS data ingestion and preprocessing
│   ├── anomaly_detector.py   # Isolation Forest anomaly detection
│   ├── satellite_processor.py # SAR image processing
│   ├── feature_extractor.py  # GLCM texture feature extraction
│   ├── spill_classifier.py   # SVM classifier
│   ├── database.py           # Database models and operations
│   └── alert_system.py       # Alert generation
├── web/
│   ├── app.py                # Flask web application
│   ├── templates/
│   │   └── index.html        # Dashboard HTML
│   └── static/
│       ├── style.css         # Dashboard styling
│       └── app.js            # Frontend JavaScript
├── utils/
│   ├── __init__.py
│   └── helpers.py            # Utility functions
├── main.py                   # Main orchestration script
├── train_models.py           # Model training script
├── example_usage.py          # Example usage demonstrations
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
├── SETUP.md                  # Setup instructions
└── .gitignore               # Git ignore rules
```

## Key Components

### 1. AIS Processor (`src/ais_processor.py`)
- Loads and validates AIS data
- Calculates derived features (speed change, course change, acceleration, etc.)
- Prepares feature matrix for anomaly detection

### 2. Anomaly Detector (`src/anomaly_detector.py`)
- Implements Isolation Forest algorithm
- Trains on normal vessel behavior patterns
- Flags vessels with unusual behavior (sudden stops, erratic movements)

### 3. Satellite Processor (`src/satellite_processor.py`)
- Loads SAR satellite images
- Preprocesses images (denoising, CLAHE contrast enhancement)
- Extracts patches around anomaly locations

### 4. Feature Extractor (`src/feature_extractor.py`)
- Extracts GLCM texture features:
  - Contrast
  - Dissimilarity
  - Homogeneity
  - Energy
  - Correlation
  - Entropy

### 5. Spill Classifier (`src/spill_classifier.py`)
- SVM classifier trained on labeled spill/no-spill patches
- Provides binary classification with probability scores
- Confidence threshold filtering

### 6. Database (`src/database.py`)
- SQLite database for storing:
  - Vessel anomalies
  - Oil spill detections
  - Alerts
- SQLAlchemy ORM for data access

### 7. Alert System (`src/alert_system.py`)
- Generates alerts for anomalies and confirmed spills
- Supports email and webhook notifications
- Severity classification (low, medium, high, critical)

### 8. Web Interface (`web/app.py`)
- Flask-based dashboard
- Real-time monitoring of anomalies and detections
- Interactive map visualization
- Alert management

## Methodology

### Anomaly Detection Workflow

1. **Data Ingestion**: AIS data is ingested (from file or real-time stream)
2. **Preprocessing**: Data is validated, cleaned, and normalized
3. **Feature Engineering**: Derived features are calculated
4. **Anomaly Detection**: Isolation Forest identifies unusual patterns
5. **Flagging**: Anomalous vessels are flagged with scores

### Oil Spill Detection Workflow

1. **Trigger**: Anomaly detected at specific location
2. **Image Acquisition**: Satellite imagery requested for anomaly location
3. **Preprocessing**: SAR image is denoised and enhanced
4. **Patch Extraction**: Image is divided into overlapping patches
5. **Feature Extraction**: GLCM texture features computed for each patch
6. **Classification**: SVM classifies each patch as spill/no-spill
7. **Aggregation**: Results aggregated to determine overall spill probability
8. **Alert**: If spill confirmed, alert is generated

## Study Areas

The system supports two study areas:

1. **Off Mumbai Coast** (Default)
   - Bounding box: 18.5°N-19.5°N, 72.5°E-73.5°E
   - Data URL: Provided in config

2. **Gulf of Mexico - North American Waters**
   - Bounding box: 25.0°N-30.0°N, 97.0°W-90.0°W
   - Data URL: Provided in config

## Usage Examples

### Training Models
```bash
python train_models.py
```

### Running Detection
```bash
python main.py --ais-file data/ais/data.csv --satellite-image data/satellite/image.tif
```

### Using Python API
```python
from main import OilSpillDetectionSystem

system = OilSpillDetectionSystem(study_area="mumbai")
results = system.run(ais_file_path="data.csv", satellite_image_path="image.tif")
```

### Web Interface
```bash
python web/app.py
# Open http://localhost:5000
```

## Technical Specifications

### Algorithms
- **Isolation Forest**: 
  - n_estimators: 100
  - contamination: 0.1 (10% expected anomalies)
  - Random state: 42

- **SVM Classifier**:
  - Kernel: RBF
  - C: 1.0
  - Gamma: 'scale'
  - Probability: True

### Image Processing
- Patch size: 64x64 pixels
- Overlap: 50%
- GLCM distances: [1]
- GLCM angles: [0°, 45°, 90°, 135°]
- Gray levels: 256

### Database
- SQLite database (can be configured for PostgreSQL/MySQL)
- Tables: vessel_anomalies, oil_spill_detections, alerts

## Future Enhancements

1. **Real-time AIS Streaming**: Integration with live AIS data feeds
2. **Multiple Satellite Sources**: Support for various satellite imagery APIs
3. **Deep Learning**: CNN-based spill detection for improved accuracy
4. **Automated Reporting**: PDF report generation for regulatory authorities
5. **Mobile App**: Mobile interface for field monitoring
6. **Historical Analysis**: Trend analysis and pattern recognition
7. **Multi-temporal Analysis**: Time-series analysis of spill evolution

## Dependencies

Key Python packages:
- numpy, pandas: Data processing
- scikit-learn: Machine learning algorithms
- scikit-image: Image processing and GLCM
- opencv-python: Image preprocessing
- flask: Web framework
- sqlalchemy: Database ORM
- scipy: Statistical functions

See `requirements.txt` for complete list.

## Performance Considerations

- **Anomaly Detection**: Fast, processes thousands of records per second
- **Satellite Processing**: Depends on image size; typically processes patches in batches
- **Database**: SQLite suitable for moderate data volumes; consider PostgreSQL for production
- **Web Interface**: Updates every 30 seconds; can be adjusted

## License & Credits

Developed for research and environmental protection purposes.

## Contact & Support

For issues or questions, refer to the documentation in `README.md` and `SETUP.md`.

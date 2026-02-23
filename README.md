# Automated Oil Spill Detection System

An automated system for early detection of oil spills using AIS (Automatic Identification System) data and satellite imagery.

## Overview

This system integrates real-time vessel tracking (AIS) with satellite remote sensing to enable early detection and reporting of oil spills. The framework uses:

1. **Isolation Forest** for unsupervised detection of vessel anomalies from AIS data
2. **Support Vector Machine (SVM)** for classifying potential spills from SAR satellite imagery

## Architecture

The system consists of two primary detection layers:

### Layer 1: AIS-based Anomaly Detection
- Real-time AIS data ingestion and preprocessing
- Anomaly detection using Isolation Forest algorithm
- Monitors vessel parameters: MMSI, latitude, longitude, SOG, COG, heading, draught
- Flags vessels with suspicious behaviors (sudden speed drops, erratic movements)

### Layer 2: Satellite-based Oil Spill Verification
- SAR image acquisition for anomaly locations
- Image preprocessing (grayscale conversion, patch extraction)
- GLCM texture feature extraction (contrast, entropy, homogeneity, dissimilarity)
- SVM classification for spill/no-spill detection

## Project Structure

```
oil_spill_detection/
├── config/
│   └── config.py              # Configuration settings
├── data/
│   ├── ais/                   # AIS data storage
│   ├── satellite/             # Satellite imagery storage
│   └── models/                # Trained models
├── src/
│   ├── ais_processor.py      # AIS data ingestion and preprocessing
│   ├── anomaly_detector.py    # Isolation Forest anomaly detection
│   ├── satellite_processor.py # Satellite image processing
│   ├── feature_extractor.py  # GLCM feature extraction
│   ├── spill_classifier.py   # SVM classifier
│   ├── database.py           # Database models and operations
│   └── alert_system.py       # Alert generation
├── web/
│   ├── app.py                # Flask web application
│   ├── templates/            # HTML templates
│   └── static/               # CSS, JS files
├── utils/
│   └── helpers.py            # Utility functions
├── main.py                   # Main orchestration script
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (create `.env` file):
```
AIS_DATA_SOURCE=<your_ais_data_source>
SATELLITE_API_KEY=<your_satellite_api_key>
DATABASE_URL=sqlite:///oil_spill_detection.db
```

## Usage

### Training the Models

```bash
python train_models.py
```

### Running the Detection System

```bash
python main.py
```

### Starting the Web Interface

```bash
python web/app.py
```

Then navigate to `http://localhost:5000` in your browser.

## Study Areas

- Option 1: Off Mumbai coast
- Option 2: Gulf of Mexico - North American waters

## Methodology

1. **AIS Anomaly Detection**: Isolation Forest identifies vessels with unusual behavior patterns
2. **Satellite Verification**: SAR imagery is analyzed using GLCM texture features and SVM classification
3. **Alert Generation**: Confirmed spills trigger alerts to regulatory authorities

## License

This project is developed for research and environmental protection purposes.

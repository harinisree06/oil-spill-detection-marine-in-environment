"""
Interactive Script: Run Detection and View Results
Helps user run detection and see results on dashboard
"""
import sys
from pathlib import Path
import logging
import webbrowser
import time

sys.path.append(str(Path(__file__).parent))

from main import OilSpillDetectionSystem

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Run detection and guide user to view results"""
    
    print("\n" + "="*70)
    print("🔍 OIL SPILL DETECTION - RUN AND VIEW")
    print("="*70 + "\n")
    
    # Step 1: Check AIS file
    ais_file = Path("data/ais/ais_data.csv")
    if not ais_file.exists():
        logger.error(f"❌ AIS file not found: {ais_file}")
        logger.info("Please ensure your AIS CSV is at: data/ais/ais_data.csv")
        input("\nPress Enter to exit...")
        return
    
    logger.info(f"✅ Found AIS file: {ais_file}")
    
    # Step 2: Check satellite images
    satellite_dir = Path("data/satellite")
    satellite_images = list(satellite_dir.glob("*.png")) + \
                      list(satellite_dir.glob("*.tif")) + \
                      list(satellite_dir.glob("*.tiff")) + \
                      list(satellite_dir.glob("*.jpg")) + \
                      list(satellite_dir.glob("*.jpeg"))
    
    if not satellite_images:
        logger.warning("⚠️  No satellite images found in data/satellite/")
        logger.info("   The system will detect AIS anomalies but won't verify spills.")
        logger.info("   To detect spills: Add satellite images to data/satellite/ and re-run.")
        satellite_image_path = None
    else:
        satellite_image_path = str(satellite_images[0])
        logger.info(f"✅ Found satellite image: {satellite_image_path}")
        logger.info(f"   (Using first image, {len(satellite_images)} total found)")
    
    # Step 3: Run detection
    print("\n" + "-"*70)
    print("🚀 STARTING DETECTION PIPELINE...")
    print("-"*70 + "\n")
    
    try:
        system = OilSpillDetectionSystem(study_area="mumbai")
        
        results = system.run(
            ais_file_path=str(ais_file),
            satellite_image_path=satellite_image_path
        )
        
        # Summary
        print("\n" + "="*70)
        print("✅ DETECTION COMPLETE!")
        print("="*70)
        print(f"📊 AIS Records Processed: {results['ais_records']}")
        print(f"🚨 Vessel Anomalies Detected: {results['anomalies']}")
        print(f"🛢️  Spill Detections: {sum(1 for r in results['detections'] if r['is_spill'])}")
        print(f"🔔 Alerts Generated: {results['alerts']}")
        print("="*70)
        
        # Instructions
        print("\n" + "📋 NEXT STEPS:")
        print("-"*70)
        print("1. Make sure web dashboard is running:")
        print("   → Open a terminal and run: python web/app.py")
        print("   → Or check if it's already running")
        print()
        print("2. Open/Refresh your browser:")
        print("   → Go to: http://localhost:5000")
        print("   → Press F5 to refresh the page")
        print()
        print("3. You should now see:")
        print("   ✅ Updated statistics (not zeros)")
        print("   ✅ Markers on the map")
        print("   ✅ Alerts and detections in sidebar")
        print("-"*70)
        
        # Ask if user wants to open browser
        print("\n🌐 Would you like to open the dashboard in your browser?")
        response = input("   (y/n, or press Enter for yes): ").strip().lower()
        
        if response != 'n':
            try:
                webbrowser.open('http://localhost:5000')
                print("   ✅ Opening browser...")
                print("   💡 If dashboard shows zeros, refresh the page (F5)")
            except:
                print("   ⚠️  Could not open browser automatically")
                print("   💡 Please open http://localhost:5000 manually")
        
        print("\n" + "="*70)
        print("✨ Detection complete! Check your dashboard for results.")
        print("="*70 + "\n")
        
    except Exception as e:
        logger.error(f"❌ Error during detection: {e}", exc_info=True)
        print("\n" + "="*70)
        print("❌ DETECTION FAILED")
        print("="*70)
        print("\n🔧 Troubleshooting:")
        print("1. Make sure models are trained: python train_models.py")
        print("2. Check AIS CSV format (columns: mmsi, timestamp, latitude, longitude, ...)")
        print("3. Ensure all dependencies installed: pip install -r requirements-core.txt")
        print("4. Check error message above for details")
        print("="*70 + "\n")
    
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()

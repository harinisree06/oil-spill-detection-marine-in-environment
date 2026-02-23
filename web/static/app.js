// Initialize map
const map = L.map('map').setView([19.0, 72.8], 10);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
}).addTo(map);

// Marker groups
const anomalyMarkers = L.layerGroup().addTo(map);
const spillMarkers = L.layerGroup().addTo(map);

// Color markers based on severity
function getMarkerColor(score, isSpill) {
    if (isSpill) return 'red';
    if (score < -0.5) return 'orange';
    if (score < -0.2) return 'yellow';
    return 'blue';
}

// Fetch and display data
async function fetchStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        document.getElementById('total-anomalies').textContent = stats.total_anomalies;
        document.getElementById('total-detections').textContent = stats.total_detections;
        document.getElementById('confirmed-spills').textContent = stats.confirmed_spills;
        document.getElementById('pending-alerts').textContent = stats.pending_alerts;
    } catch (error) {
        console.error('Error fetching stats:', error);
    }
}

async function fetchMapData() {
    try {
        const response = await fetch('/api/map-data');
        const data = await response.json();
        
        // Clear existing markers
        anomalyMarkers.clearLayers();
        spillMarkers.clearLayers();
        
        // Add anomaly markers
        data.anomalies.forEach(anomaly => {
            const marker = L.circleMarker([anomaly.lat, anomaly.lon], {
                radius: 8,
                fillColor: getMarkerColor(anomaly.score, false),
                color: '#333',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.7
            });
            
            marker.bindPopup(`
                <strong>Vessel Anomaly</strong><br>
                MMSI: ${anomaly.mmsi}<br>
                Score: ${anomaly.score.toFixed(3)}<br>
                Time: ${new Date(anomaly.timestamp).toLocaleString()}
            `);
            
            anomalyMarkers.addLayer(marker);
        });
        
        // Add detection markers
        data.detections.forEach(detection => {
            const marker = L.circleMarker([detection.lat, detection.lon], {
                radius: 10,
                fillColor: detection.is_spill ? 'red' : 'green',
                color: '#333',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.8
            });
            
            const popupContent = `
                <strong>${detection.is_spill ? '🛢️ OIL SPILL DETECTED' : '✅ No Spill'}</strong><br>
                Confidence: ${(detection.confidence * 100).toFixed(1)}%<br>
                Time: ${new Date(detection.timestamp).toLocaleString()}<br>
                <button onclick="viewDetectionImage(${detection.id})" style="margin-top: 10px; padding: 5px 10px; background: #667eea; color: white; border: none; border-radius: 5px; cursor: pointer;">
                    📷 View Image & Compare
                </button>
            `;
            
            marker.bindPopup(popupContent);
            marker.detectionId = detection.id;
            marker.detectionData = detection;
            
            // Click handler to show image
            marker.on('click', function() {
                viewDetectionImage(detection.id);
            });
            
            spillMarkers.addLayer(marker);
        });
    } catch (error) {
        console.error('Error fetching map data:', error);
    }
}

async function fetchAlerts() {
    try {
        const response = await fetch('/api/alerts');
        const alerts = await response.json();
        
        const alertsList = document.getElementById('alerts-list');
        alertsList.innerHTML = '';
        
        if (alerts.length === 0) {
            alertsList.innerHTML = '<p style="color: #666;">No pending alerts</p>';
            return;
        }
        
        alerts.slice(0, 5).forEach(alert => {
            const item = document.createElement('div');
            item.className = `alert-item ${alert.severity}`;
            item.innerHTML = `
                <p><strong>${alert.alert_type.toUpperCase()}</strong></p>
                <p>${alert.message}</p>
                <p class="timestamp">${new Date(alert.created_at).toLocaleString()}</p>
            `;
            alertsList.appendChild(item);
        });
    } catch (error) {
        console.error('Error fetching alerts:', error);
    }
}

async function fetchDetections() {
    try {
        const response = await fetch('/api/detections');
        const detections = await response.json();
        
        const detectionsList = document.getElementById('detections-list');
        detectionsList.innerHTML = '';
        
        if (detections.length === 0) {
            detectionsList.innerHTML = '<p style="color: #666;">No detections</p>';
            return;
        }
        
        detections.slice(0, 5).forEach(detection => {
            const item = document.createElement('div');
            item.className = `detection-item ${detection.is_spill ? 'spill' : 'no-spill'}`;
            item.style.cursor = 'pointer';
            item.onclick = () => viewDetectionImage(detection.id);
            item.innerHTML = `
                <p><strong>${detection.is_spill ? '🛢️ SPILL DETECTED' : '✅ No Spill'}</strong></p>
                <p>Location: (${detection.latitude.toFixed(4)}, ${detection.longitude.toFixed(4)})</p>
                <p>Confidence: ${(detection.confidence_score * 100).toFixed(1)}%</p>
                <p>Patches: ${detection.spill_patches}/${detection.patch_count}</p>
                <p class="timestamp">${new Date(detection.detected_at).toLocaleString()}</p>
                <p style="color: #667eea; margin-top: 5px;">👆 Click to view image</p>
            `;
            detectionsList.appendChild(item);
        });
    } catch (error) {
        console.error('Error fetching detections:', error);
    }
}

// Update data periodically
function updateData() {
    fetchStats();
    fetchMapData();
    fetchAlerts();
    fetchDetections();
}

// Initial load
updateData();

// Update every 30 seconds
setInterval(updateData, 30000);

// Image viewing functions - Simulate: random image from dataset vs no-spill reference, then compare
async function viewDetectionImage(detectionId) {
    try {
        document.getElementById('modalTitle').textContent = 'Simulating satellite capture & comparing...';
        document.getElementById('imageDetails').innerHTML = '<p>Loading...</p>';
        document.getElementById('detectionResult').innerHTML = '';
        document.getElementById('modalImage').src = '';
        document.getElementById('imageModal').style.display = 'block';

        const response = await fetch(`/api/detection/${detectionId}/simulate-compare`);
        const data = await response.json();

        if (!data.success) {
            document.getElementById('imageDetails').innerHTML = `<p class="error">${data.error || 'Failed to run simulation'}</p>`;
            return;
        }

        document.getElementById('modalTitle').textContent = 'View Image & Compare (Simulation)';

        const spillVerdict = data.spill_verdict || {};
        const isSpill = spillVerdict.is_spill === true || data.spill_detected_comparison === true;

        let imagesHtml = '';
        if (data.reference_image_base64) {
            imagesHtml += `<div class="compare-pair"><h4>No-spill reference (dataset)</h4><img src="data:image/png;base64,${data.reference_image_base64}" alt="Reference" class="compare-thumb"></div>`;
        }
        if (data.simulated_image_base64) {
            imagesHtml += `<div class="compare-pair"><h4>Simulated capture at vessel (random from dataset)</h4><img src="data:image/png;base64,${data.simulated_image_base64}" alt="Simulated" class="compare-thumb"></div>`;
        }
        if (data.comparison_image_base64) {
            imagesHtml += `<div class="compare-pair"><h4>Difference map</h4><img src="data:image/png;base64,${data.comparison_image_base64}" alt="Comparison" class="compare-thumb"></div>`;
        }

        document.getElementById('imageDetails').innerHTML = `
            <h3>Simulation at location</h3>
            <p><strong>Latitude:</strong> ${data.latitude.toFixed(4)} | <strong>Longitude:</strong> ${data.longitude.toFixed(4)}</p>
            <p><strong>Similarity:</strong> ${(data.similarity * 100).toFixed(1)}% | <strong>Mean difference:</strong> ${data.mean_difference.toFixed(2)}</p>
            <p><strong>Changes detected:</strong> ${data.has_changes ? 'Yes' : 'No'} | <strong>Spill regions (comparison):</strong> ${(data.spill_regions && data.spill_regions.region_count) || 0}</p>
            <div class="compare-grid">${imagesHtml}</div>
        `;

        const resultDiv = document.getElementById('detectionResult');
        if (isSpill) {
            resultDiv.className = 'spill-detected';
            resultDiv.innerHTML = `
                <h3>🚨 OIL SPILL DETECTED (Simulation)</h3>
                <p><strong>Verdict:</strong> Spill detected (compared with no-spill reference dataset).</p>
                ${spillVerdict.confidence != null ? `<p><strong>Confidence:</strong> ${(spillVerdict.confidence * 100).toFixed(1)}%</p>` : ''}
                ${spillVerdict.spill_patches != null ? `<p><strong>Spill patches:</strong> ${spillVerdict.spill_patches} / ${spillVerdict.total_patches}</p>` : ''}
            `;
        } else {
            resultDiv.className = 'no-spill';
            resultDiv.innerHTML = `
                <h3>✅ NO SPILL DETECTED (Simulation)</h3>
                <p><strong>Verdict:</strong> No oil spill (compared with no-spill reference dataset).</p>
                ${spillVerdict.confidence != null ? `<p><strong>Confidence:</strong> ${(spillVerdict.confidence * 100).toFixed(1)}%</p>` : ''}
            `;
        }

        document.getElementById('imageModal').style.display = 'block';
    } catch (error) {
        console.error('Error loading image:', error);
        document.getElementById('imageDetails').innerHTML = `<p class="error">Error: ${error.message}. Ensure images are in data/satellite/ (and optionally data/satellite/no_spill/).</p>`;
    }
}

function closeImageModal() {
    document.getElementById('imageModal').style.display = 'none';
}

function openImageUpload() {
    document.getElementById('uploadModal').style.display = 'block';
}

function closeUploadModal() {
    document.getElementById('uploadModal').style.display = 'none';
    document.getElementById('uploadForm').reset();
    document.getElementById('uploadResult').innerHTML = '';
}

// Handle image upload and detection
document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData();
    const fileInput = document.getElementById('imageFile');
    const lat = document.getElementById('uploadLat').value;
    const lon = document.getElementById('uploadLon').value;
    
    if (!fileInput.files[0]) {
        alert('Please select an image file');
        return;
    }
    
    formData.append('image', fileInput.files[0]);
    formData.append('latitude', lat);
    formData.append('longitude', lon);
    
    const resultDiv = document.getElementById('uploadResult');
    resultDiv.innerHTML = '<p>Processing image... Please wait.</p>';
    resultDiv.className = '';
    
    try {
        const response = await fetch('/api/detect-image', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            resultDiv.className = result.is_spill ? 'spill-detected' : 'no-spill';
            resultDiv.innerHTML = `
                <h3>${result.is_spill ? '🛢️ OIL SPILL DETECTED!' : '✅ NO SPILL DETECTED'}</h3>
                <p><strong>Confidence:</strong> ${(result.confidence * 100).toFixed(1)}%</p>
                <p><strong>Spill Patches:</strong> ${result.spill_patches} / ${result.total_patches}</p>
                <p>Detection ID: ${result.detection_id}</p>
                <p style="margin-top: 10px;"><strong>💡 Refresh the page to see it on the map!</strong></p>
            `;
            
            // Refresh data after a delay
            setTimeout(() => {
                updateData();
            }, 2000);
        } else {
            resultDiv.className = 'error';
            resultDiv.innerHTML = `<p>Error: ${result.error || 'Unknown error'}</p>`;
        }
    } catch (error) {
        resultDiv.className = 'error';
        resultDiv.innerHTML = `<p>Error: ${error.message}</p>`;
    }
});

// Image Comparison Functions
function openImageCompare() {
    document.getElementById('compareModal').style.display = 'block';
}

function closeCompareModal() {
    document.getElementById('compareModal').style.display = 'none';
    document.getElementById('compareForm').reset();
    document.getElementById('compareResult').innerHTML = '';
    document.getElementById('compareImageContainer').style.display = 'none';
}

document.getElementById('compareForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData();
    const file1 = document.getElementById('compareImage1').files[0];
    const file2 = document.getElementById('compareImage2').files[0];
    
    if (!file1 || !file2) {
        alert('Please select both images');
        return;
    }
    
    formData.append('image1', file1);
    formData.append('image2', file2);
    
    const resultDiv = document.getElementById('compareResult');
    const imageContainer = document.getElementById('compareImageContainer');
    resultDiv.innerHTML = '<p>Comparing images... Please wait.</p>';
    resultDiv.className = '';
    imageContainer.style.display = 'none';
    
    try {
        const response = await fetch('/api/compare-images', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            resultDiv.className = result.spill_detected ? 'spill-detected' : 'no-spill';
            resultDiv.innerHTML = `
                <h3>${result.spill_detected ? '🛢️ OIL SPILL DETECTED!' : '✅ NO SPILL DETECTED'}</h3>
                <p><strong>Similarity:</strong> ${(result.similarity * 100).toFixed(1)}%</p>
                <p><strong>Mean Difference:</strong> ${result.mean_difference.toFixed(2)}</p>
                <p><strong>Has Changes:</strong> ${result.has_changes ? 'Yes' : 'No'}</p>
                <p><strong>Spill Regions Found:</strong> ${result.spill_regions.region_count}</p>
                <p><strong>Total Spill Area:</strong> ${result.spill_regions.total_area} pixels</p>
            `;
            
            // Show comparison image
            if (result.comparison_image_base64) {
                document.getElementById('compareResultImage').src = `data:image/png;base64,${result.comparison_image_base64}`;
                imageContainer.style.display = 'block';
            }
        } else {
            resultDiv.className = 'error';
            resultDiv.innerHTML = `<p>Error: ${result.error || 'Unknown error'}</p>`;
        }
    } catch (error) {
        resultDiv.className = 'error';
        resultDiv.innerHTML = `<p>Error: ${error.message}</p>`;
    }
});

// Ship Lookup Functions
function openShipLookup() {
    document.getElementById('shipLookupModal').style.display = 'block';
}

function closeShipLookupModal() {
    document.getElementById('shipLookupModal').style.display = 'none';
    document.getElementById('shipLookupForm').reset();
    document.getElementById('shipLookupResult').innerHTML = '';
}

document.getElementById('shipLookupForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const imo = document.getElementById('imoNumber').value.trim();
    
    if (!imo || imo.length !== 7) {
        alert('Please enter a valid 7-digit IMO number');
        return;
    }
    
    const resultDiv = document.getElementById('shipLookupResult');
    resultDiv.innerHTML = '<p>Looking up ship information... Please wait.</p>';
    resultDiv.className = '';
    
    try {
        const response = await fetch(`/api/ship-lookup/${imo}`);
        const result = await response.json();
        
        if (result.success && result.ship) {
            const ship = result.ship;
            resultDiv.className = 'success';
            resultDiv.innerHTML = `
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin-top: 15px;">
                    <h3>🚢 Ship Details</h3>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 15px;">
                        <div><strong>IMO Number:</strong> ${ship.imo || 'N/A'}</div>
                        <div><strong>Ship Name:</strong> ${ship.name || 'N/A'}</div>
                        <div><strong>Ship Type:</strong> ${ship.ship_type || 'N/A'}</div>
                        <div><strong>Flag:</strong> ${ship.flag || 'N/A'}</div>
                        <div><strong>Gross Tonnage:</strong> ${ship.gross_tonnage ? ship.gross_tonnage.toLocaleString() : 'N/A'}</div>
                        <div><strong>Deadweight:</strong> ${ship.deadweight ? ship.deadweight.toLocaleString() : 'N/A'}</div>
                        <div><strong>Length:</strong> ${ship.length ? ship.length + ' m' : 'N/A'}</div>
                        <div><strong>Width:</strong> ${ship.width ? ship.width + ' m' : 'N/A'}</div>
                        <div><strong>Year Built:</strong> ${ship.year_built || 'N/A'}</div>
                        <div><strong>Status:</strong> ${ship.status || 'N/A'}</div>
                        <div><strong>Owner:</strong> ${ship.owner || 'N/A'}</div>
                        <div><strong>Operator:</strong> ${ship.operator || 'N/A'}</div>
                    </div>
                    ${ship.last_position ? `
                        <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #ddd;">
                            <h4>Last Known Position</h4>
                            <p><strong>Latitude:</strong> ${ship.last_position.latitude.toFixed(4)}</p>
                            <p><strong>Longitude:</strong> ${ship.last_position.longitude.toFixed(4)}</p>
                            <p><strong>Timestamp:</strong> ${new Date(ship.last_position.timestamp).toLocaleString()}</p>
                        </div>
                    ` : ''}
                    ${ship.source === 'mock_data' ? '<p style="color: #666; font-size: 0.9em; margin-top: 10px;"><em>Note: Using mock data. Connect to real API for live data.</em></p>' : ''}
                </div>
            `;
        } else {
            resultDiv.className = 'error';
            resultDiv.innerHTML = `<p>Error: ${result.error || 'Ship not found'}</p>`;
        }
    } catch (error) {
        resultDiv.className = 'error';
        resultDiv.innerHTML = `<p>Error: ${error.message}</p>`;
    }
});

// Close modals when clicking outside
window.onclick = function(event) {
    const imageModal = document.getElementById('imageModal');
    const uploadModal = document.getElementById('uploadModal');
    const compareModal = document.getElementById('compareModal');
    const shipLookupModal = document.getElementById('shipLookupModal');
    
    if (event.target == imageModal) {
        closeImageModal();
    }
    if (event.target == uploadModal) {
        closeUploadModal();
    }
    if (event.target == compareModal) {
        closeCompareModal();
    }
    if (event.target == shipLookupModal) {
        closeShipLookupModal();
    }
}

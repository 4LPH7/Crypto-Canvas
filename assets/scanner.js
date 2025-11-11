// This file will be loaded automatically by Dash because it's in the /assets folder.

// Wait for the window to load to ensure all Dash components are ready
window.addEventListener('load', function () {

    // Check if the html5-qrcode library is loaded
    if (typeof Html5Qrcode === 'undefined') {
        console.error('Html5Qrcode library not loaded. QR scanning will not work.');
        return;
    }

    // --- Get DOM elements ---
    const scanButton = document.getElementById('btn-scan-qr');
    const stopButton = document.getElementById('btn-stop-scan');
    const qrReaderDivId = 'qr-reader';
    const bundleTextarea = document.getElementById('input-bundle-text');
    
    // We need to store the scanner instance globally so the stop button can access it
    let html5QrCodeScanner = null;

    // --- Success Callback ---
    const onScanSuccess = (decodedText, decodedResult) => {
        // Handle the scanned code here.
        console.log(`Scan result: ${decodedText}`);

        // 1. Stop the scanner
        if (html5QrCodeScanner) {
            html5QrCodeScanner.stop().then(() => {
                console.log("QR Code scanning stopped.");
                // 2. Update button visibility
                scanButton.style.display = 'inline-block';
                stopButton.style.display = 'none';
            }).catch(err => {
                console.error("Error stopping scanner:", err);
            });
        }

        // 3. Set the value of the Dash textarea
        // We must also dispatch an 'input' event so Dash/React
        // recognizes the change in the component's value.
        bundleTextarea.value = decodedText;
        const event = new Event('input', { bubbles: true });
        bundleTextarea.dispatchEvent(event);
    };

    // --- Failure Callback (optional) ---
    const onScanFailure = (error) => {
        // This will fire continuously when no QR code is found.
        // We can leave it empty to avoid spamming the console.
        // console.warn(`QR scan failure: ${error}`);
    };

    // --- Scan Button Click Listener ---
    if (scanButton) {
        scanButton.addEventListener('click', () => {
            try {
                // Create a new scanner instance
                html5QrCodeScanner = new Html5Qrcode(qrReaderDivId);
                
                // Update button visibility
                scanButton.style.display = 'none';
                stopButton.style.display = 'inline-block';
                
                // Start scanning
                html5QrCodeScanner.start(
                    { facingMode: "environment" }, // Use the rear camera
                    {
                        fps: 10, // Scan 10 times per second
                        qrbox: { width: 250, height: 250 } // Show a 250x250px scanning box
                    },
                    onScanSuccess, // Success callback
                    onScanFailure  // Failure callback
                ).catch(err => {
                    console.error("Error starting QR scanner:", err);
                    // Revert button visibility on error
                    scanButton.style.display = 'inline-block';
                    stopButton.style.display = 'none';
                });

            } catch (err) {
                console.error("Could not create Html5Qrcode instance:", err);
            }
        });
    }

    // --- Stop Button Click Listener ---
    if (stopButton) {
        stopButton.addEventListener('click', () => {
            if (html5QrCodeScanner) {
                html5QrCodeScanner.stop().then(() => {
                    console.log("QR Code scanning stopped manually.");
                    // Update button visibility
                    scanButton.style.display = 'inline-block';
                    stopButton.style.display = 'none';
                }).catch(err => {
                    console.error("Error stopping scanner:", err);
                });
            }
        });
    }
});
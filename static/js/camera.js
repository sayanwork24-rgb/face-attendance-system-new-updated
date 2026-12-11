
const startButton = document.getElementById("start-camera");
const stopButton = document.getElementById("stop-camera");

const cameraStatus = document.getElementById("camera-status");
const attendanceResult = document.getElementById("attendance-result");

const cameraFeed = document.getElementById("camera-feed");
const cameraPlaceholder = document.getElementById("camera-placeholder");

let isStarting = false;
let isStopping = false;
let isPolling = false;
let pollingTimer = null;


// =====================================
// VIDEO STREAM CONNECTION
// =====================================

function waitForFirstFrame(timeoutMs = 10000) {

    return new Promise((resolve, reject) => {

        let finished = false;
        let checkTimer = null;
        let timeoutTimer = null;

        function cleanup() {

            clearInterval(checkTimer);
            clearTimeout(timeoutTimer);

            cameraFeed.onload = null;
            cameraFeed.onerror = null;
        }

        function finish(error) {

            if (finished) return;

            finished = true;
            cleanup();

            if (error) {
                reject(error);
            } else {
                resolve();
            }
        }

        function checkFrame() {

            if (
                cameraFeed.complete &&
                cameraFeed.naturalWidth > 0 &&
                cameraFeed.naturalHeight > 0
            ) {
                finish();
            }
        }

        cameraFeed.onload = checkFrame;

        cameraFeed.onerror = () => {
            finish(new Error("Unable to load webcam video."));
        };

        checkTimer = setInterval(checkFrame, 100);

        timeoutTimer = setTimeout(() => {
            finish(new Error("Live video loading timeout."));
        }, timeoutMs);

        // Check immediately in case the first frame is already available
        checkFrame();
    });
}


// =====================================
// START CAMERA
// =====================================

async function startCamera() {

    if (isStarting || isStopping) return;

    isStarting = true;

    startButton.disabled = true;
    stopButton.disabled = true;

    cameraStatus.textContent = "Starting camera...";

    try {

        const response = await fetch("/camera/start", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Camera start failed.");
        }

        cameraStatus.textContent = "Connecting live video...";

        cameraPlaceholder.style.display = "none";
        cameraFeed.style.display = "block";

        // Set handlers before assigning the stream URL
        const framePromise = waitForFirstFrame();

        cameraFeed.src =
            "/camera/video_feed?t=" + Date.now();

        await framePromise;

        cameraStatus.textContent = "Running";
        attendanceResult.textContent = "Waiting for student...";

        stopButton.disabled = false;

        startStatusUpdates();

    } catch (error) {

        cameraStatus.textContent = "Error: " + error.message;

        cameraFeed.removeAttribute("src");
        cameraFeed.style.display = "none";

        cameraPlaceholder.style.display = "block";

        stopStatusUpdates();

        // Release backend camera if stream connection failed
        try {

            await fetch("/camera/stop", {
                method: "POST"
            });

        } catch (stopError) {

            console.error("Camera cleanup failed:", stopError);
        }

        startButton.disabled = false;
        stopButton.disabled = true;

    } finally {

        isStarting = false;
    }
}


// =====================================
// STOP CAMERA
// =====================================

async function stopCamera() {

    if (isStopping || isStarting) return;

    isStopping = true;
    stopButton.disabled = true;

    cameraStatus.textContent = "Stopping camera...";

    // Close browser stream immediately
    cameraFeed.removeAttribute("src");
    cameraFeed.style.display = "none";

    cameraPlaceholder.style.display = "block";

    stopStatusUpdates();

    try {

        const response = await fetch("/camera/stop", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Camera stop failed.");
        }

        cameraStatus.textContent = "Stopped";
        attendanceResult.textContent = "Camera stopped.";

        startButton.disabled = false;

    } catch (error) {

        cameraStatus.textContent = "Error: " + error.message;

        stopButton.disabled = false;

    } finally {

        isStopping = false;
    }
}


// =====================================
// UPDATE CAMERA STATUS
// =====================================

async function updateCameraStatus() {

    if (isPolling || isStopping) return;

    isPolling = true;

    try {

        const response = await fetch("/camera/status", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Status request failed.");
        }

        const data = await response.json();

        if (data.status === "stopped") {

            cameraStatus.textContent = "Stopped";

            cameraFeed.removeAttribute("src");
            cameraFeed.style.display = "none";

            cameraPlaceholder.style.display = "block";

            startButton.disabled = false;
            stopButton.disabled = true;

            stopStatusUpdates();

            return;
        }

        cameraStatus.textContent = "Running";

        attendanceResult.textContent =
            data.display_text ||
            data.message ||
            "Processing...";

        if (data.attendance) {

            attendanceResult.textContent =
                (data.student || "Student") +
                " | " +
                data.attendance.message;
        }

    } catch (error) {

        cameraStatus.textContent =
            "Unable to get camera status.";

    } finally {

        isPolling = false;
    }
}


// =====================================
// STATUS POLLING
// =====================================

function startStatusUpdates() {

    if (pollingTimer !== null) return;

    async function poll() {

        if (pollingTimer === null) return;

        await updateCameraStatus();

        if (pollingTimer !== null) {

            pollingTimer = setTimeout(poll, 1000);
        }
    }

    pollingTimer = setTimeout(poll, 0);
}


function stopStatusUpdates() {

    if (pollingTimer !== null) {

        clearTimeout(pollingTimer);
        pollingTimer = null;
    }
}


// =====================================
// BUTTON EVENTS
// =====================================

startButton.addEventListener("click", startCamera);

stopButton.addEventListener("click", stopCamera);


// =====================================
// PAGE CLOSE
// =====================================

window.addEventListener("pagehide", () => {

    stopStatusUpdates();

    // Ask the backend to release the webcam when leaving the page
    fetch("/camera/stop", {
        method: "POST",
        keepalive: true
    }).catch(() => {});

});

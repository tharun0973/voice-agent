const conversationEl = document.getElementById("conversation");
const form = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const simulateUpdate = document.getElementById("simulate-update");
const statusEl = document.getElementById("status");
const audioPlayer = document.getElementById("audio-player");
const recordBtn = document.getElementById("record-btn");

let sessionId = window.localStorage.getItem("riverwood-session") || null;
let mediaRecorder;
let audioChunks = [];

function appendMessage(role, text) {
    const message = document.createElement("article");
    message.className = `message ${role}`;

    const label = document.createElement("span");
    label.className = "label";
    label.textContent = role === "assistant" ? "Miss Riverwood" : "You";

    const body = document.createElement("p");
    body.textContent = text;

    message.append(label, body);
    conversationEl.appendChild(message);
    conversationEl.scrollTop = conversationEl.scrollHeight;
}

async function sendMessage(text) {
    if (!text.trim()) return;
    statusEl.textContent = "Speaking with Miss Riverwood…";

    appendMessage("user", text);
    userInput.value = "";

    try {
        const response = await fetch("/api/conversation", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                session_id: sessionId,
                user_input: text,
                simulate_update: simulateUpdate.checked,
            }),
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || "Something went wrong");
        }

        const data = await response.json();
        sessionId = data.session_id;
        window.localStorage.setItem("riverwood-session", sessionId);

        appendMessage("assistant", data.assistant_text);

        if (data.audio_base64) {
            const audioSrc = `data:audio/mpeg;base64,${data.audio_base64}`;
            audioPlayer.src = audioSrc;
            await audioPlayer.play();
        }

        statusEl.textContent = "";
    } catch (error) {
        console.error(error);
        statusEl.textContent = `Error: ${error.message}`;
    }
}

form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = userInput.value;
    sendMessage(text);
});

async function ensureRecorder() {
    if (mediaRecorder) return;
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
            audioChunks.push(event.data);
        }
    };
    mediaRecorder.onstop = handleRecordingStop;
}

async function handleRecordingStop() {
    statusEl.textContent = "Transcribing…";
    const blob = new Blob(audioChunks, { type: "audio/webm" });
    audioChunks = [];

    const formData = new FormData();
    formData.append("file", blob, "recording.webm");

    try {
        const response = await fetch("/api/transcribe", {
            method: "POST",
            body: formData,
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || "Transcription failed");
        }

        const data = await response.json();
        if (data.text) {
            userInput.value = data.text;
            statusEl.textContent = "Transcription complete. Review and send.";
        }
    } catch (error) {
        console.error(error);
        statusEl.textContent = `Error: ${error.message}`;
    }
}

function startRecording() {
    if (!mediaRecorder) return;
    audioChunks = [];
    statusEl.textContent = "Recording… release to stop";
    mediaRecorder.start();
    recordBtn.classList.add("active");
}

function stopRecording() {
    if (!mediaRecorder) return;
    if (mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
    }
    recordBtn.classList.remove("active");
}

recordBtn.addEventListener("mousedown", async () => {
    try {
        await ensureRecorder();
        startRecording();
    } catch (error) {
        statusEl.textContent = "Mic permission denied.";
        console.error(error);
    }
});

recordBtn.addEventListener("mouseup", stopRecording);
recordBtn.addEventListener("mouseleave", () => {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        stopRecording();
    }
});

recordBtn.addEventListener("touchstart", async (event) => {
    event.preventDefault();
    try {
        await ensureRecorder();
        startRecording();
    } catch (error) {
        statusEl.textContent = "Mic permission denied.";
        console.error(error);
    }
});

recordBtn.addEventListener("touchend", (event) => {
    event.preventDefault();
    stopRecording();
});

const resetStatus = () => {
    statusEl.textContent = "";
};

userInput.addEventListener("focus", resetStatus);

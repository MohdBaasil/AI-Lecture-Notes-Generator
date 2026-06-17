/**
 * Frontend JavaScript for Nebula AI Lecture Companion
 * Handles state management, tabs, live recording visualizer, chatbot, study materials, collapsible map, and history.
 */

// ===== Global State =====
const state = {
    currentLectureId: null,
    title: "Untitled Lecture Workspace",
    audioFile: null,
    audioBlob: null,
    transcription: "",
    summary: "",
    summarySkipped: false,
    duration: 0,
    
    // Study Materials
    flashcards: [],
    quiz: [],
    currentCardIndex: 0,
    currentQuizIndex: 0,
    quizScore: 0,
    quizAnswered: false,

    // Chat History
    chatHistory: [],

    // Concept Map
    conceptMap: null,

    // Live Recording Visualizer
    isRecording: false,
    mediaRecorder: null,
    recordedChunks: [],
    audioContext: null,
    analyser: null,
    dataArray: null,
    animationFrameId: null
};

// ===== UI Element References =====
const elements = {
    // Nav Items
    navItems: document.querySelectorAll('.nav-item'),
    tabContents: document.querySelectorAll('.tab-content'),
    navNotesBtn: document.getElementById('navNotesBtn'),
    navChatBtn: document.getElementById('navChatBtn'),
    navStudyBtn: document.getElementById('navStudyBtn'),
    navMapBtn: document.getElementById('navMapBtn'),
    
    // Header
    currentLectureTitle: document.getElementById('currentLectureTitle'),
    lectureMetaText: document.getElementById('lectureMetaText'),
    statusText: document.getElementById('statusText'),
    statusDot: document.querySelector('.status-dot'),

    // History
    historyList: document.getElementById('historyList'),
    saveLectureBtn: document.getElementById('saveLectureBtn'),

    // Tab 1: Transcribe
    languageSelect: document.getElementById('languageSelect'),
    engineSelect: document.getElementById('engineSelect'),
    audioFile: document.getElementById('audioFile'),
    uploadArea: document.getElementById('uploadArea'),
    uploadLabel: document.querySelector('.upload-label'),
    recordBtn: document.getElementById('recordBtn'),
    stopRecordBtn: document.getElementById('stopRecordBtn'),
    recordingStatus: document.getElementById('recordingStatus'),
    recordingTime: document.getElementById('recordingTime'),
    audioVisualizer: document.getElementById('audioVisualizer'),
    fileInfo: document.getElementById('fileInfo'),
    fileName: document.getElementById('fileName'),
    fileSize: document.getElementById('fileSize'),
    fileDuration: document.getElementById('fileDuration'),
    transcribeBtn: document.getElementById('transcribeBtn'),
    transcribeLoading: document.getElementById('transcribeLoading'),
    
    // YouTube Import
    videoUrlInput: document.getElementById('videoUrlInput'),
    importUrlBtn: document.getElementById('importUrlBtn'),
    urlLoading: document.getElementById('urlLoading'),

    // Tab 2: Notes & Export
    transcriptionText: document.getElementById('transcriptionText'),
    transcriptionWordCount: document.getElementById('transcriptionWordCount'),
    summarizeBtn: document.getElementById('summarizeBtn'),
    skipSummaryBtn: document.getElementById('skipSummaryBtn'),
    summarizeLoading: document.getElementById('summarizeLoading'),
    summaryPanel: document.getElementById('summaryPanel'),
    summarySkippedBanner: document.getElementById('summarySkippedBanner'),
    summaryContentArea: document.getElementById('summaryContentArea'),
    summaryText: document.getElementById('summaryText'),
    lectureTitle: document.getElementById('lectureTitle'),
    downloadPdfBtn: document.getElementById('downloadPdfBtn'),
    copyTextBtn: document.getElementById('copyTextBtn'),
    downloadLoading: document.getElementById('downloadLoading'),

    // Tab 3: Q&A Chat
    chatFeed: document.getElementById('chatFeed'),
    chatInput: document.getElementById('chatInput'),
    sendChatBtn: document.getElementById('sendChatBtn'),

    // Tab 4: Study Center
    generateStudyBtn: document.getElementById('generateStudyBtn'),
    studyTabs: document.getElementById('studyTabs'),
    studySubtabs: document.querySelectorAll('.study-tab-btn'),
    studySubcontents: document.querySelectorAll('.study-subcontent'),
    studyLoading: document.getElementById('studyLoading'),
    studyPlaceholder: document.getElementById('studyPlaceholder'),
    flashcard: document.getElementById('flashcard'),
    cardFrontText: document.getElementById('cardFrontText'),
    cardBackText: document.getElementById('cardBackText'),
    prevCardBtn: document.getElementById('prevCardBtn'),
    nextCardBtn: document.getElementById('nextCardBtn'),
    cardIndicator: document.getElementById('cardIndicator'),
    quizIndex: document.getElementById('quizIndex'),
    quizScore: document.getElementById('quizScore'),
    quizQuestionText: document.getElementById('quizQuestionText'),
    quizOptions: document.getElementById('quizOptions'),
    quizExplanation: document.getElementById('quizExplanation'),
    explanationText: document.getElementById('explanationText'),
    nextQuestionBtn: document.getElementById('nextQuestionBtn'),
    restartQuizBtn: document.getElementById('restartQuizBtn'),
    flashcardsSubtab: document.getElementById('flashcards-subtab'),
    quizSubtab: document.getElementById('quiz-subtab'),

    // Tab 5: Concept Map
    generateMapBtn: document.getElementById('generateMapBtn'),
    mapPlaceholder: document.getElementById('mapPlaceholder'),
    conceptTreeMap: document.getElementById('conceptTreeMap'),
    mapLoading: document.getElementById('mapLoading'),

    // Toast Container
    notificationContainer: document.getElementById('notificationContainer')
};

// ===== Initial Initialization =====
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

function initApp() {
    setupTabSwitching();
    setupAudioListeners();
    setupDragAndDrop();
    setupUrlImportListeners();
    setupTranscriptionListeners();
    setupChatListeners();
    setupStudyListeners();
    setupMapListeners();
    setupHistoryListeners();
    
    // Load local history list
    refreshHistoryList();
    
    // Clear canvas visualizer
    const ctx = elements.audioVisualizer.getContext('2d');
    ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
    ctx.fillRect(0, 0, elements.audioVisualizer.width, elements.audioVisualizer.height);
    
    showNotification("Nebula AI companion ready.", "info");
}

// ===== Tab Switcher =====
function setupTabSwitching() {
    elements.navItems.forEach(item => {
        item.addEventListener('click', () => {
            if (item.disabled) return;
            
            const tabId = item.getAttribute('data-tab');
            
            // Toggle active menu items
            elements.navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            // Toggle active tab sections
            elements.tabContents.forEach(content => {
                content.classList.remove('active');
                if (content.id === tabId) {
                    content.classList.add('active');
                }
            });
        });
    });
}

// Enable Workspace Tabs once transcription exists
function enableWorkspaceTabs() {
    elements.navNotesBtn.disabled = false;
    elements.navChatBtn.disabled = false;
    elements.navStudyBtn.disabled = false;
    elements.navMapBtn.disabled = false;
    elements.saveLectureBtn.disabled = false;
}

// ===== Audio Recording and Web Audio Visualizer =====
function setupAudioListeners() {
    elements.audioFile.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            loadSelectedFile(file);
        }
    });

    // Recording actions
    elements.recordBtn.addEventListener('click', startRecording);
    elements.stopRecordBtn.addEventListener('click', stopRecording);
}

function setupDragAndDrop() {
    const area = elements.uploadArea;
    if (!area) return;

    ['dragenter', 'dragover'].forEach(eventName => {
        area.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            area.classList.add('dragging');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        area.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            area.classList.remove('dragging');
        }, false);
    });

    area.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const file = dt.files[0];
        if (file) {
            loadSelectedFile(file);
        }
    }, false);
}

function setupUrlImportListeners() {
    elements.importUrlBtn.addEventListener('click', startUrlTranscription);
    elements.videoUrlInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            startUrlTranscription();
        }
    });
}

async function startUrlTranscription() {
    const url = elements.videoUrlInput.value.trim();
    if (!url) {
        showNotification("Please enter a valid YouTube or online video link.", "error");
        return;
    }

    try {
        elements.urlLoading.classList.remove('hidden');
        elements.importUrlBtn.disabled = true;
        updateStatus("Downloading & Transcribing...", "warning");

        const response = await fetch('/api/transcribe-url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: url,
                language: elements.languageSelect.value,
                engine: elements.engineSelect.value
            })
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Failed transcribing URL.');
        }

        const res = await response.json();
        
        if (!res.transcription || res.transcription.trim().length === 0) {
            showNotification("No speech could be detected in this video. Please try another link or language.", "error");
            updateStatus("ASR Empty Result", "warning");
            elements.urlLoading.classList.add('hidden');
            elements.importUrlBtn.disabled = false;
            return;
        }

        state.transcription = res.transcription;
        state.duration = res.duration;
        state.title = res.title || "YouTube Video Import";
        elements.lectureTitle.value = state.title;

        // Reset local file selection since we imported from URL
        state.audioFile = null;
        state.audioBlob = null;
        elements.fileInfo.classList.remove('hidden');
        elements.fileName.textContent = `Online Video: ${state.title}`;
        elements.fileSize.textContent = "N/A (Streamed)";
        elements.fileDuration.textContent = Math.round(state.duration);
        elements.transcribeBtn.disabled = true;

        // Populate transcription tab
        elements.transcriptionText.value = state.transcription;
        updateTranscriptionWordCount();

        elements.urlLoading.classList.add('hidden');
        elements.importUrlBtn.disabled = false;
        elements.videoUrlInput.value = "";
        
        enableWorkspaceTabs();
        updateStatus("Lecture Transcribed", "success");
        showNotification("Video audio imported & transcribed successfully!", "success");

        // Navigate to Step 2
        elements.navNotesBtn.click();

    } catch (err) {
        showNotification(err.message, 'error');
        console.error(err);
        elements.urlLoading.classList.add('hidden');
        elements.importUrlBtn.disabled = false;
        updateStatus("URL Import Failure", "danger");
    }
}

function loadSelectedFile(file) {
    state.audioFile = file;
    state.audioBlob = file;
    
    elements.fileName.textContent = file.name;
    elements.fileSize.textContent = (file.size / 1024 / 1024).toFixed(2) + ' MB';
    elements.fileDuration.textContent = 'Estimating...';
    elements.fileInfo.classList.remove('hidden');
    elements.transcribeBtn.disabled = false;
    
    // Estimate audio duration locally using librosa-style fallback or HTML5 audio elements
    const objectUrl = URL.createObjectURL(file);
    const dummyAudio = new Audio();
    dummyAudio.src = objectUrl;
    dummyAudio.addEventListener('loadedmetadata', () => {
        elements.fileDuration.textContent = Math.round(dummyAudio.duration);
        state.duration = dummyAudio.duration;
        URL.revokeObjectURL(objectUrl);
    });

    state.title = file.name.split('.').slice(0, -1).join('.') || file.name;
    elements.lectureTitle.value = state.title;
    
    showNotification(`File loaded: ${file.name}`, 'success');
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        
        state.mediaRecorder = new MediaRecorder(stream);
        state.recordedChunks = [];
        state.isRecording = true;
        
        state.mediaRecorder.ondataavailable = (e) => {
            if (e.data.size > 0) {
                state.recordedChunks.push(e.data);
            }
        };

        state.mediaRecorder.onstop = () => {
            state.audioBlob = new Blob(state.recordedChunks, { type: 'audio/wav' });
            state.audioFile = new File([state.audioBlob], 'voice_recording.wav', { type: 'audio/wav' });
            
            elements.fileName.textContent = 'voice_recording.wav';
            elements.fileSize.textContent = (state.audioBlob.size / 1024 / 1024).toFixed(2) + ' MB';
            elements.fileInfo.classList.remove('hidden');
            elements.transcribeBtn.disabled = false;
            
            // Update duration
            elements.fileDuration.textContent = Math.round(state.duration);
            
            showNotification('Audio recording compiled.', 'success');
        };

        state.mediaRecorder.start();
        
        // Start live visualizer
        initVisualizer(stream);
        
        // Timer
        let seconds = 0;
        elements.recordingTime.textContent = '00:00';
        state.recordingTimer = setInterval(() => {
            seconds++;
            state.duration = seconds;
            const mins = Math.floor(seconds / 60);
            const secs = seconds % 60;
            elements.recordingTime.textContent = 
                `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
        }, 1000);

        // UI toggles
        elements.recordBtn.classList.add('hidden');
        elements.stopRecordBtn.classList.remove('hidden');
        elements.recordingStatus.classList.remove('hidden');
        
        showNotification('Recording active. Speaking visualizer started.', 'info');
    } catch (err) {
        showNotification('Failed to access microphone.', 'error');
        console.error(err);
    }
}

function stopRecording() {
    if (state.mediaRecorder && state.isRecording) {
        state.mediaRecorder.stop();
        state.isRecording = false;
        clearInterval(state.recordingTimer);
        
        // Stop all audio tracks from stream
        state.mediaRecorder.stream.getTracks().forEach(track => track.stop());
        
        if (state.animationFrameId) {
            cancelAnimationFrame(state.animationFrameId);
        }

        elements.recordBtn.classList.remove('hidden');
        elements.stopRecordBtn.classList.add('hidden');
        elements.recordingStatus.classList.add('hidden');
    }
}

function initVisualizer(stream) {
    state.audioContext = new (window.AudioContext || window.webkitAudioContext)();
    state.analyser = state.audioContext.createAnalyser();
    const source = state.audioContext.createMediaStreamSource(stream);
    source.connect(state.analyser);
    
    state.analyser.fftSize = 128;
    const bufferLength = state.analyser.frequencyBinCount;
    state.dataArray = new Uint8Array(bufferLength);
    
    const canvas = elements.audioVisualizer;
    const ctx = canvas.getContext('2d');
    
    function draw() {
        if (!state.isRecording) return;
        state.animationFrameId = requestAnimationFrame(draw);
        
        state.analyser.getByteFrequencyData(state.dataArray);
        
        ctx.fillStyle = 'rgba(11, 15, 25, 0.4)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        const barWidth = (canvas.width / bufferLength) * 1.5;
        let barHeight;
        let x = 0;
        
        for (let i = 0; i < bufferLength; i++) {
            barHeight = state.dataArray[i] / 4.5;
            
            // Beautiful violet to indigo gradients
            const r = 139 + (i * 2);
            const g = 92 - (i * 1);
            const b = 246;
            
            ctx.fillStyle = `rgb(${r}, ${g}, ${b})`;
            ctx.fillRect(x, canvas.height - barHeight, barWidth - 1, barHeight);
            
            x += barWidth;
        }
    }
    
    draw();
}

// ===== Transcription & Summarization =====
function setupTranscriptionListeners() {
    elements.transcribeBtn.addEventListener('click', startTranscription);
    elements.summarizeBtn.addEventListener('click', generateSummary);
    elements.skipSummaryBtn.addEventListener('click', skipSummary);
    elements.downloadPdfBtn.addEventListener('click', downloadPDF);
    elements.copyTextBtn.addEventListener('click', copySummary);
    
    // Realtime word counts
    elements.transcriptionText.addEventListener('input', () => {
        state.transcription = elements.transcriptionText.value;
        updateTranscriptionWordCount();
    });
    
    elements.summaryText.addEventListener('input', () => {
        state.summary = elements.summaryText.value;
    });
}

async function startTranscription() {
    if (!state.audioFile) return;
    
    try {
        elements.transcribeLoading.classList.remove('hidden');
        elements.transcribeBtn.disabled = true;
        updateStatus("Transcribing...", "warning");
        
        const formData = new FormData();
        formData.append('audio', state.audioFile);
        formData.append('language', elements.languageSelect.value);
        formData.append('engine', elements.engineSelect.value);
        
        const response = await fetch('/api/transcribe', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Failed transcribing.');
        }
        
        const res = await response.json();
        
        if (!res.transcription || res.transcription.trim().length === 0) {
            showNotification("No speech could be detected in this audio file. Please try a different file or check the language setting.", "error");
            updateStatus("ASR Empty Result", "warning");
            elements.transcribeLoading.classList.add('hidden');
            elements.transcribeBtn.disabled = false;
            return;
        }

        state.transcription = res.transcription;
        
        // Update elements
        elements.transcriptionText.value = state.transcription;
        updateTranscriptionWordCount();
        
        elements.transcribeLoading.classList.add('hidden');
        enableWorkspaceTabs();
        updateStatus("Lecture Transcribed", "success");
        showNotification("Speech converted successfully!", "success");
        
        // Auto navigate to Step 2
        elements.navNotesBtn.click();
        
    } catch (err) {
        showNotification(err.message, 'error');
        console.error(err);
        elements.transcribeLoading.classList.add('hidden');
        elements.transcribeBtn.disabled = false;
        updateStatus("ASR Failure", "danger");
    }
}

function updateTranscriptionWordCount() {
    const text = state.transcription;
    const words = text.trim().split(/\s+/).filter(w => w.length > 0).length;
    elements.transcriptionWordCount.textContent = `${words.toLocaleString()} words`;
}

async function generateSummary() {
    if (!state.transcription) return;
    
    try {
        elements.summarizeLoading.classList.remove('hidden');
        elements.summarizeBtn.disabled = true;
        
        const response = await fetch('/api/summarize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: state.transcription })
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Summarization failed');
        }
        
        const res = await response.json();
        state.summary = res.summary;
        state.summarySkipped = false;
        
        elements.summaryText.value = state.summary;
        elements.summarySkippedBanner.classList.add('hidden');
        elements.summaryContentArea.classList.remove('hidden');
        
        elements.summarizeLoading.classList.add('hidden');
        elements.summarizeBtn.disabled = false;
        showNotification("AI Notes generated!", "success");
    } catch (err) {
        showNotification(err.message, 'error');
        elements.summarizeLoading.classList.add('hidden');
        elements.summarizeBtn.disabled = false;
    }
}

function skipSummary() {
    state.summary = "";
    state.summarySkipped = true;
    
    elements.summarySkippedBanner.classList.remove('hidden');
    elements.summaryContentArea.classList.add('hidden');
    document.getElementById('exportFull').checked = true;
    showNotification("BART Summary skipped.", "info");
}

async function downloadPDF() {
    if (!state.transcription) return;
    
    try {
        elements.downloadLoading.classList.remove('hidden');
        elements.downloadPdfBtn.disabled = true;
        
        const title = elements.lectureTitle.value || state.title || 'Lecture Notes';
        const exportType = document.querySelector('input[name="exportType"]:checked').value;
        
        const response = await fetch('/api/export-pdf', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: title,
                transcription: state.transcription,
                summary: state.summary || "",
                type: exportType
            })
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'PDF Generation failed');
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${title.replace(/\s+/g, '_')}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => {
            window.URL.revokeObjectURL(url);
        }, 250);
        
        elements.downloadLoading.classList.add('hidden');
        elements.downloadPdfBtn.disabled = false;
        showNotification("PDF Export complete!", "success");
    } catch (err) {
        showNotification(err.message, 'error');
        elements.downloadLoading.classList.add('hidden');
        elements.downloadPdfBtn.disabled = false;
    }
}

function copySummary() {
    if (!state.summary) {
        showNotification("No summary to copy", "error");
        return;
    }
    navigator.clipboard.writeText(state.summary).then(() => {
        showNotification("Summary copied to clipboard", "success");
    });
}

// ===== RAG Q&A Chatbot =====
function setupChatListeners() {
    elements.sendChatBtn.addEventListener('click', sendChatMessage);
    elements.chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
}

async function sendChatMessage() {
    const text = elements.chatInput.value.trim();
    if (!text || !state.transcription) return;
    
    // Append user message
    appendChatBubble('user', text);
    elements.chatInput.value = "";
    
    // Append loading bubble
    const loadingBubble = appendChatBubble('bot', '🧠 Finding context and compiling answer...');
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: text,
                transcription: state.transcription
            })
        });
        
        loadingBubble.remove();
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Failed response');
        }
        
        const res = await response.json();
        // Convert Markdown quotes / bolding to HTML tags
        const formattedAnswer = res.answer
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
            
        appendChatBubble('bot', formattedAnswer, true);
        
        // Save to chat history
        state.chatHistory.push({ sender: 'user', text });
        state.chatHistory.push({ sender: 'bot', text: res.answer });
        
    } catch (err) {
        loadingBubble.remove();
        appendChatBubble('bot', `❌ Error: ${err.message}`);
    }
}

function appendChatBubble(sender, text, isHTML = false) {
    const wrapper = document.createElement('div');
    wrapper.className = `chat-message ${sender}`;
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    if (isHTML) {
        bubble.innerHTML = text;
    } else {
        bubble.textContent = text;
    }
    
    wrapper.appendChild(bubble);
    elements.chatFeed.appendChild(wrapper);
    elements.chatFeed.scrollTop = elements.chatFeed.scrollHeight;
    
    return wrapper;
}

// ===== Study Center (Quiz & Flashcards) =====
function setupStudyListeners() {
    elements.generateStudyBtn.addEventListener('click', buildStudyMaterials);
    
    // Sub-tab toggling
    elements.studySubtabs.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.studySubtabs.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            const subtabId = btn.getAttribute('data-subtab');
            elements.studySubcontents.forEach(content => {
                content.classList.add('hidden');
                if (content.id === subtabId) {
                    content.classList.remove('hidden');
                }
            });
        });
    });

    // Flashcard Flip
    elements.flashcard.addEventListener('click', () => {
        elements.flashcard.classList.toggle('flipped');
    });

    elements.prevCardBtn.addEventListener('click', () => navigateFlashcard(-1));
    elements.nextCardBtn.addEventListener('click', () => navigateFlashcard(1));
    elements.nextQuestionBtn.addEventListener('click', loadNextQuizQuestion);
    elements.restartQuizBtn.addEventListener('click', restartQuiz);
}

async function buildStudyMaterials() {
    if (!state.transcription) return;
    
    try {
        elements.studyLoading.classList.remove('hidden');
        elements.generateStudyBtn.disabled = true;
        
        const response = await fetch('/api/generate-study-material', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ transcription: state.transcription })
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Failed materials generation.');
        }
        
        const res = await response.json();
        state.flashcards = res.flashcards;
        state.quiz = res.quiz;
        
        elements.studyLoading.classList.add('hidden');
        elements.generateStudyBtn.disabled = false;
        
        if (state.flashcards.length === 0 && state.quiz.length === 0) {
            showNotification("No distinct concepts could be parsed for study material.", "error");
            return;
        }

        // Show navigation panel and contents
        elements.studyPlaceholder.classList.add('hidden');
        elements.studyTabs.classList.remove('hidden');
        
        // Show first subtab by default
        elements.studySubtabs[0].click();
        
        // Initialize interactive displays
        state.currentCardIndex = 0;
        state.currentQuizIndex = 0;
        state.quizScore = 0;
        
        showFlashcard();
        showQuizQuestion();
        showNotification("Study deck and quiz compiled!", "success");
        
    } catch (err) {
        showNotification(err.message, 'error');
        elements.studyLoading.classList.add('hidden');
        elements.generateStudyBtn.disabled = false;
    }
}

function showFlashcard() {
    if (state.flashcards.length === 0) return;
    
    const card = state.flashcards[state.currentCardIndex];
    elements.cardFrontText.textContent = card.front;
    elements.cardBackText.textContent = card.back;
    elements.flashcard.classList.remove('flipped');
    
    elements.cardIndicator.textContent = `Card ${state.currentCardIndex + 1} of ${state.flashcards.length}`;
}

function navigateFlashcard(direction) {
    if (state.flashcards.length === 0) return;
    
    state.currentCardIndex += direction;
    if (state.currentCardIndex < 0) {
        state.currentCardIndex = state.flashcards.length - 1;
    } else if (state.currentCardIndex >= state.flashcards.length) {
        state.currentCardIndex = 0;
    }
    
    showFlashcard();
}

function showQuizQuestion() {
    if (state.quiz.length === 0) {
        elements.quizQuestionText.textContent = "No quiz questions generated.";
        return;
    }
    
    state.quizAnswered = false;
    elements.quizExplanation.classList.add('hidden');
    elements.nextQuestionBtn.classList.add('hidden');
    elements.restartQuizBtn.classList.add('hidden');
    
    const q = state.quiz[state.currentQuizIndex];
    elements.quizIndex.textContent = `Question ${state.currentQuizIndex + 1} of ${state.quiz.length}`;
    elements.quizScore.textContent = `Score: ${state.quizScore}/${state.quiz.length}`;
    
    elements.quizQuestionText.textContent = q.question;
    elements.quizOptions.innerHTML = "";
    
    q.options.forEach((opt, idx) => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = opt;
        btn.addEventListener('click', () => checkQuizAnswer(idx));
        elements.quizOptions.appendChild(btn);
    });
}

function checkQuizAnswer(selectedIndex) {
    if (state.quizAnswered) return;
    state.quizAnswered = true;
    
    const q = state.quiz[state.currentQuizIndex];
    const optionBtns = elements.quizOptions.querySelectorAll('.option-btn');
    
    // Disable all options
    optionBtns.forEach(btn => btn.disabled = true);
    
    // Style correct and chosen options
    optionBtns[q.correct].classList.add('correct');
    
    if (selectedIndex === q.correct) {
        state.quizScore++;
        showNotification("Correct! Good job.", "success");
    } else {
        optionBtns[selectedIndex].classList.add('wrong');
        showNotification("Incorrect answer.", "error");
    }
    
    // Update score indicator
    elements.quizScore.textContent = `Score: ${state.quizScore}/${state.quiz.length}`;
    
    // Reveal explanation and next controls
    elements.explanationText.textContent = q.explanation;
    elements.quizExplanation.classList.remove('hidden');
    
    if (state.currentQuizIndex < state.quiz.length - 1) {
        elements.nextQuestionBtn.classList.remove('hidden');
    } else {
        elements.restartQuizBtn.classList.remove('hidden');
        showNotification(`Quiz finished! Final score: ${state.quizScore}/${state.quiz.length}`, "info");
    }
}

function loadNextQuizQuestion() {
    state.currentQuizIndex++;
    if (state.currentQuizIndex < state.quiz.length) {
        showQuizQuestion();
    }
}

function restartQuiz() {
    state.currentQuizIndex = 0;
    state.quizScore = 0;
    showQuizQuestion();
}

// ===== Concept Map =====
function setupMapListeners() {
    elements.generateMapBtn.addEventListener('click', buildConceptMap);
}

async function buildConceptMap() {
    if (!state.transcription) return;
    
    try {
        elements.mapLoading.classList.remove('hidden');
        elements.generateMapBtn.disabled = true;
        
        const response = await fetch('/api/concept-map', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                transcription: state.transcription,
                title: elements.lectureTitle.value || state.title || 'Lecture Concept Overview'
            })
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Map compilation failed.');
        }
        
        const res = await response.json();
        state.conceptMap = res.concept_map;
        
        // Draw collapsible node tree
        elements.mapPlaceholder.classList.add('hidden');
        elements.conceptTreeMap.classList.remove('hidden');
        
        elements.conceptTreeMap.innerHTML = "";
        elements.conceptTreeMap.appendChild(renderTreeMapNode(state.conceptMap));
        
        elements.mapLoading.classList.add('hidden');
        elements.generateMapBtn.disabled = false;
        showNotification("Collapsible concept map updated!", "success");
    } catch (err) {
        showNotification(err.message, 'error');
        elements.mapLoading.classList.add('hidden');
        elements.generateMapBtn.disabled = false;
    }
}

function renderTreeMapNode(node) {
    const container = document.createElement('div');
    container.className = 'tree-node';
    
    const isLeaf = !node.children || node.children.length === 0;
    if (isLeaf) {
        container.classList.add('leaf');
    }
    
    const block = document.createElement('div');
    block.className = 'node-content';
    
    let caret = '';
    let icon = isLeaf ? '📄' : '📁';
    if (!isLeaf) {
        caret = '<span class="node-toggle">▶</span> ';
    }
    
    block.innerHTML = `${caret}<span class="node-icon">${icon}</span> <span class="node-name">${node.name}</span>`;
    container.appendChild(block);
    
    if (!isLeaf) {
        const childrenDiv = document.createElement('div');
        childrenDiv.className = 'node-children';
        node.children.forEach(child => {
            childrenDiv.appendChild(renderTreeMapNode(child));
        });
        container.appendChild(childrenDiv);
        
        // Toggle expansion
        block.addEventListener('click', () => {
            const toggle = block.querySelector('.node-toggle');
            toggle.classList.toggle('expanded');
            childrenDiv.classList.toggle('expanded');
        });
    }
    
    return container;
}

// ===== Lecture History Manager (localStorage) =====
function setupHistoryListeners() {
    elements.saveLectureBtn.addEventListener('click', saveCurrentWorkspace);
}

function refreshHistoryList() {
    elements.historyList.innerHTML = "";
    
    const listString = localStorage.getItem('nebula_lectures_list');
    let list = listString ? JSON.parse(listString) : [];
    
    if (list.length === 0) {
        elements.historyList.innerHTML = '<p class="empty-history">No saved lectures yet.</p>';
        return;
    }
    
    // Sort chronologically (newest first)
    list.sort((a, b) => b.timestamp - a.timestamp);
    
    list.forEach(item => {
        const div = document.createElement('div');
        div.className = 'history-item';
        
        const info = document.createElement('div');
        info.className = 'history-info';
        info.addEventListener('click', () => loadSavedWorkspace(item.id));
        
        const titleSpan = document.createElement('div');
        titleSpan.className = 'history-title';
        titleSpan.textContent = item.title;
        
        const dateSpan = document.createElement('div');
        dateSpan.className = 'history-date';
        dateSpan.textContent = new Date(item.timestamp).toLocaleString();
        
        info.appendChild(titleSpan);
        info.appendChild(dateSpan);
        
        const delBtn = document.createElement('button');
        delBtn.className = 'btn-delete-history';
        delBtn.innerHTML = '🗑️';
        delBtn.title = 'Delete Lecture';
        delBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            deleteSavedWorkspace(item.id);
        });
        
        div.appendChild(info);
        div.appendChild(delBtn);
        
        elements.historyList.appendChild(div);
    });
}

function saveCurrentWorkspace() {
    if (!state.transcription) return;
    
    const title = elements.lectureTitle.value || state.title || 'Untitled Lecture';
    const timestamp = Date.now();
    
    if (!state.currentLectureId) {
        state.currentLectureId = 'lecture_' + timestamp;
    }
    
    const payload = {
        id: state.currentLectureId,
        title: title,
        timestamp: timestamp,
        transcription: state.transcription,
        summary: state.summary,
        summarySkipped: state.summarySkipped,
        duration: state.duration,
        flashcards: state.flashcards,
        quiz: state.quiz,
        conceptMap: state.conceptMap,
        chatHistory: state.chatHistory
    };
    
    // Save state payload
    localStorage.setItem(`nebula_data_${state.currentLectureId}`, JSON.stringify(payload));
    
    // Update directory listing
    const listString = localStorage.getItem('nebula_lectures_list');
    let list = listString ? JSON.parse(listString) : [];
    
    const existingIndex = list.findIndex(item => item.id === state.currentLectureId);
    if (existingIndex > -1) {
        list[existingIndex].title = title;
        list[existingIndex].timestamp = timestamp;
    } else {
        list.push({ id: state.currentLectureId, title: title, timestamp: timestamp });
    }
    
    localStorage.setItem('nebula_lectures_list', JSON.stringify(list));
    
    // Refresh Sidebar History List
    refreshHistoryList();
    
    // Update UI headers
    state.title = title;
    elements.currentLectureTitle.textContent = title;
    
    showNotification("Lecture Workspace Saved!", "success");
}

function loadSavedWorkspace(id) {
    const rawData = localStorage.getItem(`nebula_data_${id}`);
    if (!rawData) {
        showNotification("Failed to load saved workspace.", "error");
        return;
    }
    
    const payload = JSON.parse(rawData);
    
    state.currentLectureId = payload.id;
    state.title = payload.title;
    state.transcription = payload.transcription;
    state.summary = payload.summary;
    state.summarySkipped = payload.summarySkipped;
    state.duration = payload.duration;
    state.flashcards = payload.flashcards || [];
    state.quiz = payload.quiz || [];
    state.conceptMap = payload.conceptMap || null;
    state.chatHistory = payload.chatHistory || [];
    
    // Update inputs and views
    elements.currentLectureTitle.textContent = state.title;
    elements.lectureTitle.value = state.title;
    elements.transcriptionText.value = state.transcription;
    updateTranscriptionWordCount();
    
    // Reset file info
    elements.fileInfo.classList.remove('hidden');
    elements.fileName.textContent = "Loaded from History Archive";
    elements.fileSize.textContent = "N/A";
    elements.fileDuration.textContent = Math.round(state.duration);
    elements.transcribeBtn.disabled = true;
    
    // Summary
    elements.summaryText.value = state.summary;
    if (state.summarySkipped) {
        elements.summarySkippedBanner.classList.remove('hidden');
        elements.summaryContentArea.classList.add('hidden');
    } else {
        elements.summarySkippedBanner.classList.add('hidden');
        elements.summaryContentArea.classList.remove('hidden');
    }
    
    // Restore Chat Feed
    elements.chatFeed.innerHTML = "";
    if (state.chatHistory.length === 0) {
        appendChatBubble('bot', 'Hello! I am your AI lecture assistant. Ask me anything about the transcription of this lecture!');
    } else {
        state.chatHistory.forEach(msg => {
            const formattedMsg = msg.text
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\*(.*?)\*/g, '<em>$1</em>')
                .replace(/\n/g, '<br>');
            appendChatBubble(msg.sender, formattedMsg, true);
        });
    }
    
    // Restore Study Center
    if (state.flashcards.length > 0 || state.quiz.length > 0) {
        elements.studyPlaceholder.classList.add('hidden');
        elements.studyTabs.classList.remove('hidden');
        
        state.currentCardIndex = 0;
        state.currentQuizIndex = 0;
        state.quizScore = 0;
        
        showFlashcard();
        showQuizQuestion();
    } else {
        elements.studyPlaceholder.classList.remove('hidden');
        elements.studyTabs.classList.add('hidden');
        elements.flashcardsSubtab.classList.add('hidden');
        elements.quizSubtab.classList.add('hidden');
    }
    
    // Restore Map
    if (state.conceptMap) {
        elements.mapPlaceholder.classList.add('hidden');
        elements.conceptTreeMap.classList.remove('hidden');
        elements.conceptTreeMap.innerHTML = "";
        elements.conceptTreeMap.appendChild(renderTreeMapNode(state.conceptMap));
    } else {
        elements.mapPlaceholder.classList.remove('hidden');
        elements.conceptTreeMap.classList.add('hidden');
    }
    
    // Toggles and indicator
    enableWorkspaceTabs();
    updateStatus("Workspace Loaded", "success");
    showNotification("Lecture loaded successfully.", "success");
    
    // Go to Notes view
    elements.navNotesBtn.click();
}

function deleteSavedWorkspace(id) {
    if (confirm("Are you sure you want to delete this lecture from history?")) {
        localStorage.removeItem(`nebula_data_${id}`);
        
        const listString = localStorage.getItem('nebula_lectures_list');
        let list = listString ? JSON.parse(listString) : [];
        list = list.filter(item => item.id !== id);
        localStorage.setItem('nebula_lectures_list', JSON.stringify(list));
        
        if (state.currentLectureId === id) {
            state.currentLectureId = null;
            elements.currentLectureTitle.textContent = "Untitled Lecture Workspace";
            elements.lectureMetaText.textContent = "Upload or record audio to get started";
            elements.transcriptionText.value = "";
            elements.summaryText.value = "";
            enableWorkspaceTabs();
            // Disables notes buttons
            elements.navNotesBtn.disabled = true;
            elements.navChatBtn.disabled = true;
            elements.navStudyBtn.disabled = true;
            elements.navMapBtn.disabled = true;
            elements.saveLectureBtn.disabled = true;
            // Go to transcribe step
            elements.navItems[0].click();
        }
        
        refreshHistoryList();
        showNotification("Lecture deleted.", "info");
    }
}

// ===== Common General UI Helpers =====
function updateStatus(text, type = 'info') {
    elements.statusText.textContent = text;
    elements.statusDot.className = 'status-dot';
    
    // Color glow colors
    if (type === 'success') {
        elements.statusDot.style.backgroundColor = 'var(--color-success)';
        elements.statusDot.style.boxShadow = '0 0 8px var(--color-success)';
    } else if (type === 'warning') {
        elements.statusDot.style.backgroundColor = 'var(--color-warning)';
        elements.statusDot.style.boxShadow = '0 0 8px var(--color-warning)';
    } else if (type === 'danger') {
        elements.statusDot.style.backgroundColor = 'var(--color-danger)';
        elements.statusDot.style.boxShadow = '0 0 8px var(--color-danger)';
    } else {
        elements.statusDot.style.backgroundColor = 'var(--color-secondary)';
        elements.statusDot.style.boxShadow = '0 0 8px var(--color-secondary)';
    }
}

function showNotification(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `notification ${type}`;
    
    const icons = {
        success: '✓',
        error: '✕',
        info: 'ℹ'
    };
    
    toast.textContent = `${icons[type] || 'ℹ'} ${message}`;
    elements.notificationContainer.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'toastIn 0.3s cubic-bezier(0.16, 1, 0.3, 1) reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// Session ID generation
const sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);

// DOM elements
const chatContainer = document.getElementById('chatContainer');
const questionInput = document.getElementById('questionInput');
const sendButton = document.getElementById('sendButton');
const charCount = document.getElementById('charCount');

// State
let isWaiting = false;

// Initialize
questionInput.addEventListener('input', handleInput);
questionInput.addEventListener('keydown', handleKeyDown);
sendButton.addEventListener('click', sendQuestion);

// Auto-resize textarea
function handleInput() {
    // Update character count
    const length = questionInput.value.length;
    charCount.textContent = `${length} / 500`;
    
    // Auto-resize
    questionInput.style.height = 'auto';
    questionInput.style.height = questionInput.scrollHeight + 'px';
}

// Handle Enter key
function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendQuestion();
    }
}

// Send question
async function sendQuestion() {
    const question = questionInput.value.trim();
    
    if (!question || isWaiting) return;
    
    // Clear welcome message
    const welcomeMessage = document.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    // Add user message
    addMessage(question, 'user');
    
    // Clear input
    questionInput.value = '';
    handleInput();
    
    // Set loading state
    isWaiting = true;
    sendButton.disabled = true;
    document.querySelector('.send-text').style.display = 'none';
    document.querySelector('.loading-spinner').style.display = 'inline';
    
    // Create assistant message container
    const assistantMessage = createAssistantMessage();
    const contentDiv = assistantMessage.querySelector('.message-content');
    
    try {
        // Call API with streaming
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                session_id: sessionId
            })
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        // Read streaming response
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let fullText = '';
        let metadata = null;
        
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');
            
            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    
                    if (data === '[DONE]') {
                        break;
                    }
                    
                    try {
                        const parsed = JSON.parse(data);
                        
                        if (parsed.chunk) {
                            fullText += parsed.chunk;
                            contentDiv.innerHTML = formatMarkdown(fullText);
                            scrollToBottom();
                        }
                        
                        if (parsed.metadata) {
                            metadata = parsed.metadata;
                        }
                    } catch (e) {
                        // Ignore parse errors
                    }
                }
            }
        }
        
        // Add metadata
        if (metadata) {
            addMetadata(assistantMessage, metadata);
        }
        
    } catch (error) {
        console.error('Error:', error);
        contentDiv.innerHTML = '❌ Hiba történt a válasz generálása során. Kérlek próbáld újra!';
    } finally {
        // Reset loading state
        isWaiting = false;
        sendButton.disabled = false;
        document.querySelector('.send-text').style.display = 'inline';
        document.querySelector('.loading-spinner').style.display = 'none';
        questionInput.focus();
    }
}

// Add user message
function addMessage(text, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = text;
    
    messageDiv.appendChild(contentDiv);
    chatContainer.appendChild(messageDiv);
    scrollToBottom();
}

// Create assistant message container
function createAssistantMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = '💭 Gondolkodom...';
    
    messageDiv.appendChild(contentDiv);
    chatContainer.appendChild(messageDiv);
    scrollToBottom();
    
    return messageDiv;
}

// Add metadata to message
function addMetadata(messageDiv, metadata) {
    const metadataDiv = document.createElement('div');
    metadataDiv.className = 'message-metadata';

    const stats = `⏱️ ${metadata.total_time.toFixed(2)}s | 📄 ${metadata.num_chunks} dokumentum`;
    metadataDiv.innerHTML = stats;

    // Add context preview
    if (metadata.chunks && metadata.chunks.length > 0) {
        const contextPreview = document.createElement('details');
        contextPreview.className = 'context-preview';

        const summary = document.createElement('summary');
        summary.textContent = '📚 Felhasznált kontextus';
        contextPreview.appendChild(summary);

        metadata.chunks.forEach((chunk, idx) => {
            const chunkDiv = document.createElement('div');
            chunkDiv.className = 'chunk-item';
            chunkDiv.textContent = `${idx + 1}. ${chunk.text} (relevancia: ${(chunk.score * 100).toFixed(1)}%)`;
            contextPreview.appendChild(chunkDiv);
        });

        metadataDiv.appendChild(contextPreview);
    }

    messageDiv.appendChild(metadataDiv);

    // Add feedback buttons
    addFeedbackButtons(messageDiv, metadata);
}

// Add feedback buttons to assistant message
function addFeedbackButtons(messageDiv, metadata) {
    const feedbackDiv = document.createElement('div');
    feedbackDiv.className = 'feedback-buttons';
    feedbackDiv.innerHTML = `
        <button class="feedback-btn thumbs-up" title="Hasznos válasz">👍</button>
        <button class="feedback-btn thumbs-down" title="Nem hasznos">👎</button>
        <button class="feedback-btn detailed-feedback" title="Részletes visszajelzés">💬</button>
    `;

    messageDiv.appendChild(feedbackDiv);

    // Get the question and answer
    const contentDiv = messageDiv.querySelector('.message-content');
    const answer = contentDiv.textContent;

    // Find the corresponding question (previous user message)
    const allMessages = chatContainer.querySelectorAll('.message');
    let question = '';
    for (let i = 0; i < allMessages.length; i++) {
        if (allMessages[i] === messageDiv && i > 0) {
            const prevMessage = allMessages[i - 1];
            if (prevMessage.classList.contains('user')) {
                question = prevMessage.querySelector('.message-content').textContent;
            }
            break;
        }
    }

    // Thumbs up
    feedbackDiv.querySelector('.thumbs-up').addEventListener('click', () => {
        submitFeedback(question, answer, 5, null, true, true, true);
        feedbackDiv.innerHTML = '<span class="feedback-thanks">✅ Köszönjük!</span>';
    });

    // Thumbs down
    feedbackDiv.querySelector('.thumbs-down').addEventListener('click', () => {
        submitFeedback(question, answer, 2, null, false, false, false);
        feedbackDiv.innerHTML = '<span class="feedback-thanks">✅ Köszönjük a visszajelzést!</span>';
    });

    // Detailed feedback
    feedbackDiv.querySelector('.detailed-feedback').addEventListener('click', () => {
        showDetailedFeedbackModal(question, answer);
    });
}

// Submit feedback to server
async function submitFeedback(question, answer, rating, feedbackText, helpful, accurate, complete) {
    try {
        const response = await fetch('/api/feedback', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query_id: `query_${Date.now()}`,
                session_id: sessionId,
                question: question,
                answer: answer,
                rating: rating,
                feedback_text: feedbackText,
                helpful: helpful,
                accurate: accurate,
                complete: complete
            })
        });

        if (response.ok) {
            console.log('Feedback submitted successfully');
        }
    } catch (error) {
        console.error('Error submitting feedback:', error);
    }
}

// Show detailed feedback modal
function showDetailedFeedbackModal(question, answer) {
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.style.display = 'flex';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h2>📝 Részletes visszajelzés</h2>
                <button class="close-modal">&times;</button>
            </div>
            <div class="modal-body">
                <div class="feedback-form">
                    <div class="form-group">
                        <label>Értékeld a választ (1-5):</label>
                        <div class="rating-stars">
                            <span class="star" data-rating="1">⭐</span>
                            <span class="star" data-rating="2">⭐</span>
                            <span class="star" data-rating="3">⭐</span>
                            <span class="star" data-rating="4">⭐</span>
                            <span class="star" data-rating="5">⭐</span>
                        </div>
                    </div>
                    <div class="form-group">
                        <label><input type="checkbox" class="feedback-checkbox" id="helpful-check"> Hasznos volt</label>
                    </div>
                    <div class="form-group">
                        <label><input type="checkbox" class="feedback-checkbox" id="accurate-check"> Pontos információ</label>
                    </div>
                    <div class="form-group">
                        <label><input type="checkbox" class="feedback-checkbox" id="complete-check"> Teljes válasz</label>
                    </div>
                    <div class="form-group">
                        <label>További megjegyzés (opcionális):</label>
                        <textarea id="feedback-text" rows="3" placeholder="Írj egy megjegyzést..."></textarea>
                    </div>
                    <button id="submit-detailed-feedback" class="btn-primary">Küldés</button>
                </div>
            </div>
        </div>
    `;

    document.body.appendChild(modal);

    let selectedRating = 3;

    // Star rating
    modal.querySelectorAll('.star').forEach(star => {
        star.addEventListener('click', function() {
            selectedRating = parseInt(this.dataset.rating);
            modal.querySelectorAll('.star').forEach((s, idx) => {
                if (idx < selectedRating) {
                    s.style.opacity = '1';
                } else {
                    s.style.opacity = '0.3';
                }
            });
        });
    });

    // Close modal
    modal.querySelector('.close-modal').addEventListener('click', () => {
        document.body.removeChild(modal);
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            document.body.removeChild(modal);
        }
    });

    // Submit
    modal.querySelector('#submit-detailed-feedback').addEventListener('click', async () => {
        const feedbackText = modal.querySelector('#feedback-text').value;
        const helpful = modal.querySelector('#helpful-check').checked;
        const accurate = modal.querySelector('#accurate-check').checked;
        const complete = modal.querySelector('#complete-check').checked;

        await submitFeedback(question, answer, selectedRating, feedbackText, helpful, accurate, complete);

        modal.querySelector('.modal-body').innerHTML = '<div style="text-align: center; padding: 40px;"><h3>✅ Köszönjük a visszajelzést!</h3></div>';

        setTimeout(() => {
            document.body.removeChild(modal);
        }, 2000);
    });
}

// Simple markdown formatting
function formatMarkdown(text) {
    // Bold
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Italic
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    // Line breaks
    text = text.replace(/\n/g, '<br>');
    
    // Lists (simple)
    text = text.replace(/^- (.+)$/gm, '<li>$1</li>');
    
    return text;
}

// Scroll to bottom
function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// ============================================
// DOCUMENT UPLOAD FUNCTIONALITY
// ============================================

const uploadButton = document.getElementById('uploadButton');
const uploadModal = document.getElementById('uploadModal');
const closeModal = document.getElementById('closeModal');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const uploadSubmit = document.getElementById('uploadSubmit');
const uploadProgress = document.getElementById('uploadProgress');
const uploadResult = document.getElementById('uploadResult');

let selectedFile = null;

// Open modal
uploadButton.addEventListener('click', () => {
    uploadModal.style.display = 'flex';
    resetUploadModal();
});

// Close modal
closeModal.addEventListener('click', () => {
    uploadModal.style.display = 'none';
});

// Close modal on background click
uploadModal.addEventListener('click', (e) => {
    if (e.target === uploadModal) {
        uploadModal.style.display = 'none';
    }
});

// Click to select file
uploadArea.addEventListener('click', () => {
    if (!uploadProgress.style.display || uploadProgress.style.display === 'none') {
        fileInput.click();
    }
});

// File selected
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        handleFileSelect(file);
    }
});

// Drag and drop
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    const file = e.dataTransfer.files[0];
    if (file) {
        handleFileSelect(file);
    }
});

// Handle file selection
function handleFileSelect(file) {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showUploadError('Csak PDF fájlok engedélyezettek!');
        return;
    }

    selectedFile = file;
    fileName.textContent = `📄 ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)`;

    // Show file info
    document.querySelector('.upload-prompt').style.display = 'none';
    fileInfo.style.display = 'block';
}

// Upload and process document
uploadSubmit.addEventListener('click', async () => {
    if (!selectedFile) return;

    // Show progress
    fileInfo.style.display = 'none';
    uploadProgress.style.display = 'block';
    uploadResult.style.display = 'none';

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showUploadSuccess(`✅ ${data.message}<br><br>📊 Feldolgozott chunk-ok száma: ${data.chunks}<br><br>🔍 Értékelés indítása...`);

            // Wait a bit then redirect to evaluation page
            setTimeout(() => {
                window.location.href = '/evaluation-results';
            }, 2000);
        } else {
            showUploadError(`❌ ${data.error}`);
        }

    } catch (error) {
        console.error('Upload error:', error);
        showUploadError('❌ Hiba történt a feltöltés során. Kérlek próbáld újra!');
    }
});

// Show success message
function showUploadSuccess(message) {
    uploadProgress.style.display = 'none';
    uploadResult.style.display = 'block';
    uploadResult.className = 'upload-success';
    uploadResult.innerHTML = message;
}

// Show error message
function showUploadError(message) {
    uploadProgress.style.display = 'none';
    uploadResult.style.display = 'block';
    uploadResult.className = 'upload-error';
    uploadResult.innerHTML = message;

    // Reset after 3 seconds
    setTimeout(() => {
        resetUploadModal();
    }, 3000);
}

// Reset upload modal
function resetUploadModal() {
    selectedFile = null;
    fileInput.value = '';
    document.querySelector('.upload-prompt').style.display = 'block';
    fileInfo.style.display = 'none';
    uploadProgress.style.display = 'none';
    uploadResult.style.display = 'none';
    uploadResult.className = '';
}

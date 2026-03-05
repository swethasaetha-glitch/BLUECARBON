// =============================================================================
// ENHANCED BLUE CARBON MRV PLATFORM - COMPLETE FRONTEND APPLICATION
// =============================================================================

console.log("🌊 ENHANCED BLUE CARBON MRV PLATFORM STARTING...");

// Dynamic API base URL
const API_BASE_URL = window.location.origin;
console.log(`📡 API Base URL: ${API_BASE_URL}`);

// Global state
let currentWallet = null;
let currentPage = 'home';
let lastProofFilename = null;
let ngoAuthenticated = false;
let currentNGOUser = null;
let selectedFile = null;
let charts = {};
let rotatingFactsIndex = 0;

// Blue Carbon Facts for rotation
const blueCarbonFacts = [
    "Mangrove forests can store up to 10 times more carbon per hectare than terrestrial forests!",
    "Seagrass beds can sequester carbon 35 times faster than tropical rainforests!",
    "Salt marshes store 90% of their carbon in the sediment, making it highly secure for centuries!",
    "Blue carbon ecosystems cover only 2% of ocean area but account for 50% of carbon burial!",
    "Mangroves can capture 4x more carbon than tropical forests of the same size!",
    "One hectare of seagrass can absorb the same amount of CO₂ as 15 hectares of rainforest!",
    "Blue carbon ecosystems provide $23 trillion in ecosystem services annually worldwide!"
];

// Chart configurations
const chartColors = {
    primary: '#0066cc',
    success: '#10b981',
    warning: '#f59e0b',
    error: '#ef4444',
    gray: '#64748b'
};

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log("📄 DOM Content Loaded - Starting enhanced initialization...");
    
    try {
        initializeApp();
    } catch (error) {
        console.error("❌ Failed to initialize app:", error);
        showNotification("Failed to initialize app. Check console for details.", 'error');
    }
});

function initializeApp() {
    console.log("🔧 Initializing Enhanced Blue Carbon MRV Platform...");
    
    generateWallet();
    setupEventListeners();
    setupDragAndDrop();
    loadInitialData();
    startFactRotation();
    setupCharts();
    animateStats();
    
    console.log("✅ Enhanced app initialization complete!");
}

// =============================================================================
// WALLET MANAGEMENT
// =============================================================================

function generateWallet() {
    console.log("🔑 Generating wallet address...");
    
    const chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
    let wallet = 'bluecarbon_';
    for (let i = 0; i < 16; i++) {
        wallet += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    
    currentWallet = wallet;
    
    const walletElement = document.getElementById('wallet-address');
    if (walletElement) {
        walletElement.textContent = currentWallet;
        console.log("✅ Wallet generated:", currentWallet);
    }
}

// =============================================================================
// ENHANCED EVENT LISTENERS SETUP
// =============================================================================

function setupEventListeners() {
    console.log("🎯 Setting up enhanced event listeners...");
    
    try {
        setupNavigationListeners();
        setupUploadListeners();
        setupNCCRListeners();
        setupFAQListeners();
        
        const refreshStatusBtn = document.getElementById('refresh-status-btn');
        if (refreshStatusBtn) {
            refreshStatusBtn.addEventListener('click', refreshApprovalStatus);
        }
        
        const ngoLoginForm = document.getElementById('ngo-login-form');
        if (ngoLoginForm) {
            ngoLoginForm.addEventListener('submit', handleNCCRLogin);
        }
        
        const ngoLogoutBtn = document.getElementById('ngo-logout-btn');
        if (ngoLogoutBtn) {
            ngoLogoutBtn.addEventListener('click', handleNCCRLogout);
        }

        const filterStatus = document.getElementById('filter-status');
        if (filterStatus) {
            filterStatus.addEventListener('change', filterSubmissions);
        }
        
        console.log("✅ All enhanced event listeners set up successfully");
    } catch (error) {
        console.error("❌ Error setting up event listeners:", error);
    }
}

function setupNavigationListeners() {
    const navButtons = document.querySelectorAll('.nav-btn');
    console.log(`📋 Found ${navButtons.length} navigation buttons`);
    
    navButtons.forEach(button => {
        button.addEventListener('click', function() {
            const page = this.dataset.page;
            console.log(`🔄 Switching to page: ${page}`);
            switchPage(page);
        });
    });
}

function setupUploadListeners() {
    console.log("📤 Setting up enhanced upload form listeners...");
    
    const uploadForm = document.getElementById('upload-form');
    const fileInput = document.getElementById('file-input');
    
    if (uploadForm) {
        uploadForm.addEventListener('submit', handleFormSubmit);
    }
    
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
    }
}

function setupNCCRListeners() {
    console.log("🏛️ Setting up enhanced NCCR page listeners...");
    
    const refreshBtn = document.getElementById('refresh-btn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', function() {
            loadSubmissions();
        });
    }
    
    const viewChainBtn = document.getElementById('view-chain-btn');
    if (viewChainBtn) {
        viewChainBtn.addEventListener('click', function() {
            openBlockchainModal();
        });
    }
    
    const closeModal = document.getElementById('close-modal');
    if (closeModal) {
        closeModal.addEventListener('click', function() {
            closeBlockchainModal();
        });
    }
    
    const modal = document.getElementById('blockchain-modal');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeBlockchainModal();
            }
        });
    }
}

function setupFAQListeners() {
    // FAQ listeners are handled by the toggleFAQ function
    console.log("❓ FAQ listeners set up");
}

// =============================================================================
// DRAG AND DROP FUNCTIONALITY
// =============================================================================

function setupDragAndDrop() {
    console.log("🎯 Setting up drag and drop functionality...");
    
    const uploadArea = document.getElementById('upload-area');
    if (!uploadArea) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, unhighlight, false);
    });

    uploadArea.addEventListener('drop', handleDrop, false);

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function highlight(e) {
        uploadArea.classList.add('drag-over');
    }

    function unhighlight(e) {
        uploadArea.classList.remove('drag-over');
    }

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            const file = files[0];
            if (validateFile(file)) {
                selectedFile = file;
                showImagePreview(file);
                const fileInput = document.getElementById('file-input');
                if (fileInput) {
                    const dataTransfer = new DataTransfer();
                    dataTransfer.items.add(file);
                    fileInput.files = dataTransfer.files;
                }
            }
        }
    }
}

// =============================================================================
// FILE HANDLING WITH VALIDATION AND PREVIEW
// =============================================================================

function handleFileSelect(event) {
    const file = event.target.files[0];
    
    if (file) {
        console.log(`📁 Selected file: ${file.name} (${file.size} bytes)`);
        
        if (validateFile(file)) {
            selectedFile = file;
            showImagePreview(file);
            
            const uploadArea = document.getElementById('upload-area');
            if (uploadArea) {
                uploadArea.style.borderColor = 'var(--primary-blue)';
                uploadArea.style.background = 'linear-gradient(135deg, rgba(0, 102, 204, 0.05) 0%, rgba(0, 102, 204, 0.1) 100%)';
            }
        }
    }
}

function validateFile(file) {
    // File type validation
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    if (!allowedTypes.includes(file.type)) {
        showNotification('Please select a valid image file (JPG, PNG, or WebP)', 'error');
        return false;
    }

    // File size validation (10MB limit)
    const maxSize = 10 * 1024 * 1024; // 10MB in bytes
    if (file.size > maxSize) {
        showNotification('File size must be less than 10MB', 'error');
        return false;
    }

    // Basic file validation
    if (file.size < 1024) { // Less than 1KB
        showNotification('File seems too small. Please select a valid image.', 'warning');
        return false;
    }

    return true;
}

function showImagePreview(file) {
    const preview = document.getElementById('image-preview');
    const previewImg = document.getElementById('preview-img');
    const previewName = document.getElementById('preview-name');
    const previewSize = document.getElementById('preview-size');
    const previewType = document.getElementById('preview-type');
    const previewDimensions = document.getElementById('preview-dimensions');

    if (!preview || !previewImg) return;

    const reader = new FileReader();
    reader.onload = function(e) {
        previewImg.src = e.target.result;
        
        // Get image dimensions
        previewImg.onload = function() {
            if (previewDimensions) {
                previewDimensions.textContent = `Dimensions: ${this.naturalWidth} × ${this.naturalHeight}px`;
            }
            
            // Check image quality
            if (this.naturalWidth < 800 || this.naturalHeight < 600) {
                showNotification('⚠️ Image resolution is low. Higher resolution images provide better analysis results.', 'warning');
            }
        };
    };
    reader.readAsDataURL(file);

    if (previewName) previewName.textContent = file.name;
    if (previewSize) previewSize.textContent = `Size: ${(file.size / (1024 * 1024)).toFixed(2)} MB`;
    if (previewType) previewType.textContent = `Type: ${file.type}`;

    preview.style.display = 'flex';
}

function removeImage() {
    selectedFile = null;
    const fileInput = document.getElementById('file-input');
    const preview = document.getElementById('image-preview');
    const uploadArea = document.getElementById('upload-area');

    if (fileInput) fileInput.value = '';
    if (preview) preview.style.display = 'none';
    if (uploadArea) {
        uploadArea.style.borderColor = 'var(--gray-300)';
        uploadArea.style.background = 'linear-gradient(135deg, var(--gray-50) 0%, rgba(0, 102, 204, 0.02) 100%)';
    }
}

function handleFormSubmit(event) {
    event.preventDefault();
    console.log("📤 Form submitted - starting enhanced blue carbon analysis");
    
    if (!selectedFile) {
        showNotification('Please select a blue carbon ecosystem image', 'warning');
        return;
    }
    
    analyzeImage(selectedFile);
}

// =============================================================================
// ENHANCED PROGRESS TRACKING
// =============================================================================

function showProgressTracker() {
    const tracker = document.getElementById('progress-tracker');
    if (tracker) {
        tracker.style.display = 'block';
        resetProgressSteps();
    }
}

function hideProgressTracker() {
    const tracker = document.getElementById('progress-tracker');
    if (tracker) {
        tracker.style.display = 'none';
    }
}

function resetProgressSteps() {
    const steps = document.querySelectorAll('.step');
    const progressLine = document.getElementById('progress-line');
    
    steps.forEach(step => {
        step.classList.remove('active', 'completed');
    });
    
    if (progressLine) {
        progressLine.style.width = '0%';
    }
}

function updateProgressStep(stepId, status = 'active') {
    const step = document.getElementById(stepId);
    const progressLine = document.getElementById('progress-line');
    
    if (step) {
        if (status === 'completed') {
            step.classList.add('completed');
            step.classList.remove('active');
        } else if (status === 'active') {
            step.classList.add('active');
            step.classList.remove('completed');
        }
    }
    
    // Update progress line
    const steps = ['step-upload', 'step-analyzing', 'step-calculating', 'step-complete'];
    const currentIndex = steps.indexOf(stepId);
    if (currentIndex >= 0 && progressLine) {
        const progress = ((currentIndex + (status === 'completed' ? 1 : 0.5)) / steps.length) * 100;
        progressLine.style.width = `${progress}%`;
    }
}

// =============================================================================
// ENHANCED IMAGE ANALYSIS WITH PROGRESS
// =============================================================================

async function analyzeImage(file) {
    console.log("🤖 Starting enhanced blue carbon ecosystem analysis...");
    
    showProgressTracker();
    updateProgressStep('step-upload', 'completed');
    hideResults();
    
    // Show skeleton loading
    showSkeletonLoading();
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('wallet', currentWallet);
        
        // Step 1: Upload
        updateProgressStep('step-analyzing', 'active');
        await sleep(1000); // Simulate processing time
        
        // Step 2: AI Analysis
        updateProgressStep('step-calculating', 'active');
        await sleep(1500); // Simulate processing time
        
        const controller = new AbortController();
        const timeoutId = setTimeout(() => {
            controller.abort();
        }, 45000); // Extended timeout for better UX
        
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            body: formData,
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Analysis data received:", data);
        console.log("   Response keys:", Object.keys(data));
        console.log("   trees_detected from response:", data.trees_detected);
        console.log("   estimated_co2_kg from response:", data.estimated_co2_kg);
        console.log("   carbon_credits from response:", data.carbon_credits);
        
        // CRITICAL DEBUG: Make sure displayEnhancedResults is called
        console.log("🔷 About to call displayEnhancedResults()...");
        displayEnhancedResults(data);
        console.log("🔷 displayEnhancedResults() completed");
        resetUploadForm();
        loadTokenBalance();
        loadTransactionHistory();
        
        // Celebration effect for successful analysis
        if (data.carbon_credits > 0) {
            triggerCelebration();
        }
        
        showNotification('🎉 Analysis complete! Check your results below.', 'success');
        
    } catch (error) {
        console.error("❌ Analysis failed:", error);
        
        let errorMessage = "Unknown error occurred";
        if (error.name === 'AbortError') {
            errorMessage = "Request timeout - please try again with a smaller image";
        } else if (error.message) {
            errorMessage = error.message;
        }
        
        showNotification(`Analysis failed: ${errorMessage}`, 'error');
        hideProgressTracker();
    } finally {
        hideSkeletonLoading();
    }
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function showSkeletonLoading() {
    console.log("🦴 Showing skeleton loading...");
}

function hideSkeletonLoading() {
    console.log("🦴 Hiding skeleton loading...");
}

function hideResults() {
    const results = document.getElementById('results');
    if (results) results.classList.add('hidden');
}

function displayEnhancedResults(data) {
    console.log("📊 Displaying enhanced analysis results:", data);
    console.log("   trees_detected =", data.trees_detected, "(displayed in #trees-detected)");
    console.log("   estimated_co2_kg =", data.estimated_co2_kg, "(displayed in #co2-amount)");
    console.log("   carbon_credits =", data.carbon_credits, "(displayed in #credits-amount)");
    
    lastProofFilename = data.filename || null;
    
    try {
        // Get actual values
        const treesVal = data.trees_detected || 0;
        const co2Val = data.estimated_co2_kg || 0;
        const creditsVal = data.carbon_credits || 0;
        
        console.log("   → setting trees to", treesVal);
        console.log("   → setting co2 to", co2Val);
        console.log("   → setting credits to", creditsVal);
        
        // SET VALUES DIRECTLY FIRST - ENSURE THEY APPEAR
        const treesEl = document.getElementById('trees-detected');
        const co2El = document.getElementById('co2-amount');
        const creditsEl = document.getElementById('credits-amount');
        
        if (treesEl) {
            treesEl.textContent = String(treesVal);
            console.log("✅ Set trees-detected to:", treesEl.textContent);
        } else {
            console.error("❌ Element #trees-detected not found!");
        }
        
        if (co2El) {
            co2El.textContent = co2Val.toFixed(2);
            console.log("✅ Set co2-amount to:", co2El.textContent);
        } else {
            console.error("❌ Element #co2-amount not found!");
        }
        
        if (creditsEl) {
            creditsEl.textContent = creditsVal.toFixed(3);
            console.log("✅ Set credits-amount to:", creditsEl.textContent);
        } else {
            console.error("❌ Element #credits-amount not found!");
        }
        
        // Then animate counters on top
        setTimeout(() => {
            animateCounter('trees-detected', 0, treesVal, 1000);
            animateCounter('co2-amount', 0, co2Val, 1200, 2);
            animateCounter('credits-amount', 0, creditsVal, 1400, 3);
        }, 100);
        
        const statusEl = document.getElementById('status');
        const verificationBar = document.getElementById('verification-bar');
        
        if (statusEl) {
            const approved = data.approved || false;
            statusEl.textContent = approved ? 'Verified' : 'Pending Verification';
            statusEl.className = approved ? 'result-value status-approved' : 'result-value status-pending';
            
            if (verificationBar) {
                verificationBar.style.width = approved ? '100%' : '33%';
            }
        }
        
        
        // Create analysis breakdown chart
        createAnalysisChart(data);
        
        // Update last analysis timestamp
        const lastAnalysis = document.getElementById('last-analysis');
        if (lastAnalysis) {
            lastAnalysis.textContent = new Date().toLocaleString();
        }
        
        const results = document.getElementById('results');
        console.log("🔷 Results div element:", results);
        if (results) {
            results.classList.remove('hidden');
            console.log("✅ Removed 'hidden' class from results div. Current classes:", results.className);
        } else {
            console.error("❌ Results div with id='results' not found!");
        }
        
        hideProgressTracker();
        console.log("✅ displayEnhancedResults() COMPLETE - All values should be visible");
        
    } catch (error) {
        console.error("❌ Error displaying enhanced results:", error);
        console.error("Stack trace:", error.stack);
    }
}

function animateCounter(elementId, start, end, duration, decimals = 0) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const startTime = performance.now();
    const startValue = start;
    const endValue = end;

    function updateCounter(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function for smooth animation
        const easeOutQuart = 1 - Math.pow(1 - progress, 4);
        const currentValue = startValue + (endValue - startValue) * easeOutQuart;
        
        element.textContent = currentValue.toFixed(decimals);
        
        if (progress < 1) {
            requestAnimationFrame(updateCounter);
        } else {
            element.textContent = endValue.toFixed(decimals);
        }
    }
    
    requestAnimationFrame(updateCounter);
}

function createAnalysisChart(data) {
    const canvas = document.getElementById('analysis-chart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    
    // Destroy existing chart if it exists
    if (charts.analysisChart) {
        charts.analysisChart.destroy();
    }

    const chartData = {
        labels: ['Vegetation Coverage', 'Carbon Potential', 'Ecosystem Health', 'Verification Score'],
        datasets: [{
            label: 'Analysis Metrics',
            data: [
                (data.trees_detected || 0) * 10, // Convert to percentage
                Math.min((data.estimated_co2_kg || 0) * 2, 100), // Scale CO2 to percentage
                data.approved ? 95 : 65, // Health score based on approval
                data.approved ? 100 : 35  // Verification score
            ],
            backgroundColor: [
                'rgba(0, 102, 204, 0.8)',
                'rgba(0, 200, 150, 0.8)',
                'rgba(245, 158, 11, 0.8)',
                'rgba(16, 185, 129, 0.8)'
            ],
            borderColor: [
                'rgba(0, 102, 204, 1)',
                'rgba(0, 200, 150, 1)',
                'rgba(245, 158, 11, 1)',
                'rgba(16, 185, 129, 1)'
            ],
            borderWidth: 2
        }]
    };

    charts.analysisChart = new Chart(ctx, {
        type: 'doughnut',
        data: chartData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${context.parsed}%`;
                        }
                    }
                }
            }
        }
    });
}

function triggerCelebration() {
    console.log("🎉 Triggering celebration effect!");
    
    // Canvas confetti effect
    if (typeof confetti !== 'undefined') {
        confetti({
            particleCount: 100,
            spread: 70,
            origin: { y: 0.6 }
        });
    }
}

function resetUploadForm() {
    selectedFile = null;
    const fileInput = document.getElementById('file-input');
    const preview = document.getElementById('image-preview');
    const uploadArea = document.getElementById('upload-area');
    
    if (fileInput) fileInput.value = '';
    if (preview) preview.style.display = 'none';
    if (uploadArea) {
        uploadArea.style.borderColor = 'var(--gray-300)';
        uploadArea.style.background = 'linear-gradient(135deg, var(--gray-50) 0%, rgba(0, 102, 204, 0.02) 100%)';
    }
}

// =============================================================================
// PAGE NAVIGATION
// =============================================================================

function switchPage(page) {
    console.log(`🔄 Switching to page: ${page}`);
    
    // Hide all pages
    document.querySelectorAll('.page').forEach(p => {
        p.classList.remove('active');
    });
    
    // Remove active class from all nav buttons
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected page
    const targetPage = document.getElementById(`${page}-page`);
    if (targetPage) {
        targetPage.classList.add('active');
    }
    
    // Activate corresponding nav button
    const navBtn = document.querySelector(`[data-page="${page}"]`);
    if (navBtn) {
        navBtn.classList.add('active');
    }
    
    currentPage = page;
    
    // Load page-specific data
    if (page === 'farmer') {
        loadTokenBalance();
        loadTransactionHistory();
    } else if (page === 'nccr' && ngoAuthenticated) {
        loadSubmissions();
        loadBlockchainInfo();
    }
}

// =============================================================================
// TOKEN BALANCE AND TRANSACTION MANAGEMENT
// =============================================================================

async function loadTokenBalance() {
    if (!currentWallet) return;
    
    console.log(`💰 Loading token balance for wallet: ${currentWallet}`);
    
    try {
        const response = await fetch(`${API_BASE_URL}/balance/${currentWallet}`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Balance data received:", data);
        
        const balanceElement = document.getElementById('token-balance');
        if (balanceElement) {
            const balance = data.balance || 0;
            animateCounter('token-balance', parseFloat(balanceElement.textContent) || 0, balance, 1000, 3);
        }
        
    } catch (error) {
        console.error("❌ Error loading token balance:", error);
        const balanceElement = document.getElementById('token-balance');
        if (balanceElement) {
            balanceElement.textContent = '0.000';
        }
    }
}

async function loadTransactionHistory() {
    if (!currentWallet) return;
    
    console.log(`📜 Loading transaction history for wallet: ${currentWallet}`);
    
    try {
        const response = await fetch(`${API_BASE_URL}/transactions/${currentWallet}`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Transaction history received:", data);
        
        displayTransactionHistory(data.transactions || []);
        
    } catch (error) {
        console.error("❌ Error loading transaction history:", error);
        const historyElement = document.getElementById('transaction-history');
        if (historyElement) {
            historyElement.innerHTML = '<p class="empty-state">No transactions yet</p>';
        }
    }
}

function displayTransactionHistory(transactions) {
    const historyElement = document.getElementById('transaction-history');
    if (!historyElement) return;
    
    if (!Array.isArray(transactions) || transactions.length === 0) {
        historyElement.innerHTML = '<p class="empty-state">No transactions yet</p>';
        return;
    }
    
    const transactionHTML = transactions.map(tx => `
        <div class="transaction-item">
            <div class="timestamp">${tx.formatted_timestamp || 'Unknown time'}</div>
            <div class="amount">+${tx.amount || 0} Credits</div>
            <div style="font-size: 12px; color: var(--gray-500);">
                Block: ${tx.block_hash ? tx.block_hash.substring(0, 16) + '...' : 'N/A'}
            </div>
        </div>
    `).join('');
    
    historyElement.innerHTML = transactionHTML;
    
    // Update timeline chart
    createTimelineChart(transactions);
}

function createTimelineChart(transactions) {
    const canvas = document.getElementById('timeline-chart');
    if (!canvas || !transactions.length) return;

    const ctx = canvas.getContext('2d');
    
    // Destroy existing chart if it exists
    if (charts.timelineChart) {
        charts.timelineChart.destroy();
    }

    // Process data for chart
    const labels = transactions.map((tx, index) => `T${index + 1}`);
    const data = transactions.map(tx => tx.amount || 0);

    charts.timelineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Carbon Credits',
                data: data,
                borderColor: 'rgba(0, 102, 204, 1)',
                backgroundColor: 'rgba(0, 102, 204, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: 'rgba(0, 102, 204, 1)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Credits'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Transactions'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// =============================================================================
// APPROVAL STATUS REFRESH
// =============================================================================

async function refreshApprovalStatus() {
    if (!lastProofFilename) {
        showNotification('No recent submission to check', 'warning');
        return;
    }
    
    console.log(`🔄 Refreshing approval status for: ${lastProofFilename}`);
    
    const refreshBtn = document.getElementById('refresh-status-btn');
    const originalText = refreshBtn ? refreshBtn.innerHTML : '';
    
    try {
        if (refreshBtn) {
            refreshBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Checking...';
            refreshBtn.disabled = true;
        }
        
        const response = await fetch(`${API_BASE_URL}/submissions`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Submissions data received for status check:", data);
        
        // Find our submission
        const submissions = data.submissions || [];
        const ourSubmission = submissions.find(sub => 
            sub.filename === lastProofFilename || 
            sub.farmer_address === currentWallet
        );
        
        if (ourSubmission) {
            const approved = ourSubmission.approved || false;
            const statusEl = document.getElementById('status');
            const verificationBar = document.getElementById('verification-bar');
            
            if (statusEl) {
                statusEl.textContent = approved ? 'Verified ✅' : 'Pending Verification ⏳';
                statusEl.className = approved ? 'result-value status-approved' : 'result-value status-pending';
            }
            
            if (verificationBar) {
                verificationBar.style.width = approved ? '100%' : '33%';
            }
            
            if (approved) {
                showNotification('🎉 Your submission has been approved!', 'success');
                loadTokenBalance(); // Refresh balance
                loadTransactionHistory(); // Refresh transactions
            } else {
                showNotification('⏳ Your submission is still pending review', 'info');
            }
        } else {
            showNotification('Submission not found in records', 'warning');
        }
        
    } catch (error) {
        console.error("❌ Error refreshing approval status:", error);
        showNotification('Failed to refresh status. Please try again.', 'error');
    } finally {
        if (refreshBtn) {
            refreshBtn.innerHTML = originalText;
            refreshBtn.disabled = false;
        }
    }
}

// =============================================================================
// NCCR AUTHENTICATION
// =============================================================================

async function handleNCCRLogin(event) {
    event.preventDefault();
    console.log("🔐 Handling NCCR login...");
    
    const username = document.getElementById('ngo-username').value;
    const password = document.getElementById('ngo-password').value;
    
    if (!username || !password) {
        showNotification('Please enter both username and password', 'warning');
        return;
    }
    
    const submitBtn = event.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    
    try {
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';
        submitBtn.disabled = true;
        
        const response = await fetch(`${API_BASE_URL}/ngo/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password }),
            credentials: 'include' // Include cookies
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Login failed');
        }
        
        const data = await response.json();
        console.log("✅ NCCR login successful:", data);
        
        // Update authentication state
        ngoAuthenticated = true;
        currentNGOUser = data.user;
        
        // Show dashboard and hide login
        document.getElementById('nccr-login-section').classList.add('hidden');
        document.getElementById('ngo-dashboard').classList.remove('hidden');
        
        // Update user name display
        const userNameElement = document.getElementById('ngo-user-name');
        if (userNameElement) {
            userNameElement.textContent = data.user.organization_name || data.user.username;
        }
        
        // Load dashboard data
        loadSubmissions();
        loadBlockchainInfo();
        
        showNotification(`Welcome ${data.user.username}!`, 'success');
        
    } catch (error) {
        console.error("❌ NCCR login failed:", error);
        showNotification(`Login failed: ${error.message}`, 'error');
    } finally {
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
}

async function handleNCCRLogout() {
    console.log("🔓 Handling NCCR logout...");
    
    try {
        const response = await fetch(`${API_BASE_URL}/ngo/logout`, {
            method: 'POST',
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error('Logout failed');
        }
        
        // Update authentication state
        ngoAuthenticated = false;
        currentNGOUser = null;
        
        // Show login and hide dashboard
        document.getElementById('nccr-login-section').classList.remove('hidden');
        document.getElementById('ngo-dashboard').classList.add('hidden');
        
        // Clear form
        document.getElementById('ngo-username').value = '';
        document.getElementById('ngo-password').value = '';
        
        showNotification('Logged out successfully', 'success');
        
    } catch (error) {
        console.error("❌ NCCR logout failed:", error);
        showNotification('Logout failed', 'error');
    }
}

// =============================================================================
// SUBMISSIONS MANAGEMENT
// =============================================================================

async function loadSubmissions() {
    if (!ngoAuthenticated) return;
    
    console.log("📋 Loading submissions for NCCR review...");
    
    const submissionsList = document.getElementById('submissions-list');
    if (!submissionsList) return;
    
    // Show loading skeleton
    submissionsList.innerHTML = `
        <div class="skeleton skeleton-card"></div>
        <div class="skeleton skeleton-card"></div>
        <div class="skeleton skeleton-card"></div>
    `;
    
    try {
        const response = await fetch(`${API_BASE_URL}/submissions`, {
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Submissions data received:", data);
        
        displaySubmissions(data.submissions || []);
        updateDashboardStats(data.submissions || []);
        
    } catch (error) {
        console.error("❌ Error loading submissions:", error);
        submissionsList.innerHTML = `
            <div style="text-align: center; padding: 40px; color: var(--error-red);">
                <h3>❌ Failed to Load Submissions</h3>
                <p>Error: ${error.message}</p>
                <button onclick="loadSubmissions()" class="btn btn-primary">
                    🔄 Retry
                </button>
            </div>
        `;
    }
}

function displaySubmissions(submissions) {
    const submissionsList = document.getElementById('submissions-list');
    if (!submissionsList) return;
    
    if (!Array.isArray(submissions) || submissions.length === 0) {
        submissionsList.innerHTML = '<p class="empty-state">No submissions found</p>';
        return;
    }
    
    const submissionsHTML = submissions.map(submission => `
        <div class="submission-item" data-status="${submission.approved ? 'approved' : 'pending'}">
            <div class="submission-header">
                <span class="submission-id">${submission.filename || 'Unknown File'}</span>
                <span class="submission-status status-badge-${submission.approved ? 'approved' : 'pending'}">
                    ${submission.approved ? 'Approved' : 'Pending'}
                </span>
            </div>
            <div class="submission-details">
                <div class="detail-item">
                    <strong>Farmer Address</strong>
                    ${submission.farmer_address || 'Unknown'}
                </div>
                <div class="detail-item">
                    <strong>Vegetation Detected</strong>
                    ${submission.trees_detected || 0}
                </div>
                <div class="detail-item">
                    <strong>CO₂ Estimated</strong>
                    ${submission.estimated_co2_kg || 0} kg
                </div>
                <div class="detail-item">
                    <strong>Carbon Credits</strong>
                    ${submission.carbon_credits || 0}
                </div>
                <div class="detail-item">
                    <strong>Submission Time</strong>
                    ${submission.upload_time ? new Date(submission.upload_time).toLocaleString() : 'Unknown'}
                </div>
            </div>
            ${!submission.approved ? `
                <button onclick="approveSubmission('${submission.filename}', '${submission.farmer_address}', ${submission.carbon_credits || 0})" 
                        class="btn btn-success">
                    <i class="fas fa-check"></i>
                    Approve & Mint Credits
                </button>
            ` : `
                <div style="color: var(--success-green); font-weight: 600; text-align: center; margin-top: 16px;">
                    ✅ Already Approved & Minted
                </div>
            `}
        </div>
    `).join('');
    
    submissionsList.innerHTML = submissionsHTML;
}

function updateDashboardStats(submissions) {
    const pendingCount = submissions.filter(s => !s.approved).length;
    const approvedCount = submissions.filter(s => s.approved).length;
    const totalCredits = submissions.reduce((sum, s) => sum + (s.carbon_credits || 0), 0);
    const uniqueFarmers = new Set(submissions.map(s => s.farmer_address)).size;
    
    animateCounter('pending-submissions', 0, pendingCount, 1000);
    animateCounter('approved-submissions', 0, approvedCount, 1200);
    animateCounter('credits-minted', 0, totalCredits, 1400, 3);
    animateCounter('active-farmers', 0, uniqueFarmers, 1600);
}

async function approveSubmission(filename, farmerAddress, credits) {
    console.log(`✅ Approving submission: ${filename} for ${farmerAddress} with ${credits} credits`);
    
    const button = event.target;
    const originalText = button.innerHTML;
    
    try {
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        button.disabled = true;
        
        const response = await fetch(`${API_BASE_URL}/approve`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                filename: filename,
                farmer_address: farmerAddress,
                credits: credits
            }),
            credentials: 'include'
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Approval failed');
        }
        
        const data = await response.json();
        console.log("✅ Approval successful:", data);
        
        // Reload submissions and blockchain info
        loadSubmissions();
        loadBlockchainInfo();
        
        showNotification(`✅ Approved! ${credits} credits minted for farmer.`, 'success');
        
        // Trigger celebration effect
        triggerCelebration();
        
    } catch (error) {
        console.error("❌ Approval failed:", error);
        showNotification(`Approval failed: ${error.message}`, 'error');
        
        button.innerHTML = originalText;
        button.disabled = false;
    }
}

function filterSubmissions() {
    const filter = document.getElementById('filter-status').value;
    const submissions = document.querySelectorAll('.submission-item');
    
    submissions.forEach(item => {
        const status = item.dataset.status;
        if (filter === 'all' || filter === status) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });
}

// =============================================================================
// BLOCKCHAIN INFORMATION
// =============================================================================

async function loadBlockchainInfo() {
    if (!ngoAuthenticated) return;
    
    console.log("⛓️ Loading blockchain information...");
    
    try {
        const response = await fetch(`${API_BASE_URL}/blockchain`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Blockchain data received:", data);
        
        displayBlockchainInfo(data);
        
    } catch (error) {
        console.error("❌ Error loading blockchain info:", error);
    }
}

function displayBlockchainInfo(data) {
    const elements = {
        'chain-length': data.chain_length || 0,
        'chain-valid': data.is_valid ? '✅ Valid' : '❌ Invalid',
        'total-minted': data.total_credits_minted || 0,
        'hash-rate': `${Math.random() * 1000 | 0} H/s` // Mock hash rate
    };
    
    Object.keys(elements).forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            if (typeof elements[id] === 'number') {
                animateCounter(id, 0, elements[id], 1000);
            } else {
                element.textContent = elements[id];
            }
        }
    });
}

// =============================================================================
// BLOCKCHAIN MODAL
// =============================================================================

async function openBlockchainModal() {
    console.log("🔗 Opening blockchain modal...");
    
    const modal = document.getElementById('blockchain-modal');
    const modalBody = document.getElementById('blockchain-data');
    
    if (!modal || !modalBody) {
        console.error("❌ Modal elements not found");
        showNotification("Modal not found. Check HTML structure.", 'error');
        return;
    }
    
    // Show modal
    modal.classList.remove('hidden');
    modal.style.display = 'flex';
    modalBody.innerHTML = `
        <div style="text-align: center; padding: 40px;">
            <div style="display: inline-block; width: 40px; height: 40px; border: 4px solid #f3f3f3; border-top: 4px solid #10b981; border-radius: 50%; animation: spin 1s linear infinite;"></div>
            <p style="margin-top: 20px;">Loading blockchain data...</p>
        </div>
    `;
    
    try {
        console.log(`📡 Fetching blockchain data from ${API_BASE_URL}/blockchain`);
        
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 15000);
        
        const response = await fetch(`${API_BASE_URL}/blockchain`, {
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log("✅ Blockchain data received:", data);
        
        displayBlockchainData(data.chain || []);
        
    } catch (error) {
        console.error("❌ Error loading blockchain data:", error);
        
        let errorMessage = "Unknown error occurred";
        if (error.name === 'AbortError') {
            errorMessage = "Request timed out";
        } else if (error.message) {
            errorMessage = error.message;
        }
        
        modalBody.innerHTML = `
            <div style="text-align: center; padding: 40px; color: #ef4444;">
                <h3>❌ Failed to Load Blockchain Data</h3>
                <p>Error: ${errorMessage}</p>
                <button onclick="openBlockchainModal()" style="background: #10b981; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin-top: 10px;">
                    🔄 Retry
                </button>
            </div>
        `;
    }
}

function displayBlockchainData(chain) {
    console.log(`⛓️ Displaying blockchain with ${chain.length} blocks`);
    
    const modalBody = document.getElementById('blockchain-data');
    if (!modalBody) return;
    
    if (!Array.isArray(chain) || chain.length === 0) {
        modalBody.innerHTML = '<div style="text-align: center; padding: 40px;"><p>No blockchain blocks found</p></div>';
        return;
    }
    
    const blocksHTML = chain.map((block, index) => `
        <div style="border: 2px solid var(--gray-200); border-radius: 16px; padding: 24px; margin-bottom: 20px; background: var(--gradient-card);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                <h4 style="margin: 0; color: var(--primary-blue);">Block #${block.index || index}</h4>
                <small style="color: var(--gray-500);">${block.formatted_timestamp || 'No timestamp'}</small>
            </div>
            <div style="background: var(--white); padding: 16px; border-radius: 8px; border: 1px solid var(--gray-200); font-family: monospace; font-size: 12px;">
                <div style="margin-bottom: 12px;"><strong>Hash:</strong><br><code style="word-break: break-all; color: var(--primary-blue);">${block.hash || 'N/A'}</code></div>
                <div style="margin-bottom: 12px;"><strong>Previous Hash:</strong><br><code style="word-break: break-all; color: var(--gray-600);">${block.previous_hash || 'N/A'}</code></div>
                <div style="margin-bottom: 12px;"><strong>Nonce:</strong> <span style="color: var(--success-green);">${block.nonce || 0}</span></div>
                ${block.data ? `<div><strong>Data:</strong><pre style="background: var(--gray-50); padding: 12px; margin-top: 8px; border-radius: 4px; white-space: pre-wrap; word-wrap: break-word; max-height: 200px; overflow-y: auto;">${JSON.stringify(block.data, null, 2)}</pre></div>` : ''}
            </div>
        </div>
    `).join('');
    
    modalBody.innerHTML = `
        <div style="margin-bottom: 24px;">
            <h3 style="color: var(--gray-900);">🔗 Blockchain Explorer</h3>
            <p style="color: var(--gray-600);">Total Blocks: <strong>${chain.length}</strong> | Chain Status: <strong style="color: var(--success-green);">✅ Valid</strong></p>
        </div>
        ${blocksHTML}
    `;
}

function closeBlockchainModal() {
    console.log("❌ Closing blockchain modal");
    
    const modal = document.getElementById('blockchain-modal');
    if (modal) {
        modal.classList.add('hidden');
        modal.style.display = 'none';
        console.log("✅ Modal closed");
    }
}

// =============================================================================
// INITIAL DATA LOADING
// =============================================================================

function loadInitialData() {
    console.log("📊 Loading initial platform data...");
    
    // Load farmer data if on farmer page
    if (currentPage === 'farmer') {
        loadTokenBalance();
        loadTransactionHistory();
    }
    
    // Load general statistics (mock data for demo)
    setTimeout(() => {
        animateCounter('total-ecosystems', 0, 1247, 2000);
        animateCounter('total-credits', 0, 15892, 2200);
        animateCounter('total-co2', 0, 238.7, 2400, 1);
        animateCounter('total-farmers', 0, 456, 2600);
    }, 500);
}

// =============================================================================
// FACT ROTATION
// =============================================================================

function startFactRotation() {
    console.log("💡 Starting blue carbon facts rotation...");
    
    setInterval(() => {
        rotatingFactsIndex = (rotatingFactsIndex + 1) % blueCarbonFacts.length;
        const factElement = document.querySelector('#rotating-fact .fact-text');
        if (factElement) {
            factElement.style.animation = 'none';
            factElement.textContent = blueCarbonFacts[rotatingFactsIndex];
            factElement.style.animation = 'factFadeIn 0.5s ease';
        }
    }, 5000); // Rotate every 5 seconds
}

// =============================================================================
// CHARTS INITIALIZATION
// =============================================================================

function setupCharts() {
    console.log("📊 Setting up charts...");
    
    // Create distribution chart for NCCR dashboard
    createDistributionChart();
}

function createDistributionChart() {
    const canvas = document.getElementById('distribution-chart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    
    // Sample data for ecosystem distribution
    const data = {
        labels: ['Mangroves', 'Seagrass', 'Salt Marshes', 'Coastal Wetlands'],
        datasets: [{
            label: 'Credits by Ecosystem',
            data: [45, 25, 20, 10],
            backgroundColor: [
                'rgba(0, 102, 204, 0.8)',
                'rgba(0, 200, 150, 0.8)',
                'rgba(245, 158, 11, 0.8)',
                'rgba(16, 185, 129, 0.8)'
            ],
            borderColor: [
                'rgba(0, 102, 204, 1)',
                'rgba(0, 200, 150, 1)',
                'rgba(245, 158, 11, 1)',
                'rgba(16, 185, 129, 1)'
            ],
            borderWidth: 2
        }]
    };

    charts.distributionChart = new Chart(ctx, {
        type: 'pie',
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${context.parsed}%`;
                        }
                    }
                }
            }
        }
    });
}

// =============================================================================
// ANIMATIONS AND EFFECTS
// =============================================================================

function animateStats() {
    console.log("✨ Starting stats animations...");
    
    // Add floating animation to stat cards
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        setTimeout(() => {
            card.style.animation = `fadeInUp 0.6s ease ${index * 0.1}s both`;
        }, 100);
    });
}

// =============================================================================
// FAQ FUNCTIONALITY
// =============================================================================

function toggleFAQ(questionElement) {
    const faqItem = questionElement.parentElement;
    const faqAnswer = faqItem.querySelector('.faq-answer');
    
    // Toggle active state
    faqItem.classList.toggle('active');
    faqAnswer.classList.toggle('active');
    
    // Close other FAQ items
    const allFaqItems = document.querySelectorAll('.faq-item');
    allFaqItems.forEach(item => {
        if (item !== faqItem) {
            item.classList.remove('active');
            item.querySelector('.faq-answer').classList.remove('active');
        }
    });
}

// =============================================================================
// NOTIFICATION SYSTEM
// =============================================================================

function showNotification(message, type = 'info', duration = 4000) {
    console.log(`📢 Showing ${type} notification: ${message}`);
    
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => {
        notification.remove();
    });
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    // Add icon based on type
    let icon = '';
    switch (type) {
        case 'success':
            icon = 'fas fa-check-circle';
            break;
        case 'error':
            icon = 'fas fa-exclamation-circle';
            break;
        case 'warning':
            icon = 'fas fa-exclamation-triangle';
            break;
        case 'info':
        default:
            icon = 'fas fa-info-circle';
            break;
    }
    
    notification.innerHTML = `
        <i class="${icon} notification-icon"></i>
        <span>${message}</span>
    `;
    
    // Add to body
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    // Hide and remove notification
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 300);
    }, duration);
}

// =============================================================================
// GLOBAL FUNCTIONS FOR HTML EVENT HANDLERS
// =============================================================================

// Make functions available globally for HTML onclick events
window.switchPage = switchPage;
window.approveSubmission = approveSubmission;
window.openBlockchainModal = openBlockchainModal;
window.closeBlockchainModal = closeBlockchainModal;
window.refreshApprovalStatus = refreshApprovalStatus;
window.toggleFAQ = toggleFAQ;
window.removeImage = removeImage;

// =============================================================================
// PERIODIC UPDATES
// =============================================================================

// Refresh data every 30 seconds
setInterval(() => {
    if (currentPage === 'farmer' && currentWallet) {
        console.log("🔄 Periodic update: refreshing balance and transactions");
        loadTokenBalance();
        loadTransactionHistory();
    }
    
    if (currentPage === 'nccr' && ngoAuthenticated) {
        console.log("🔄 Periodic update: refreshing NCCR dashboard");
        loadSubmissions();
        loadBlockchainInfo();
    }
}, 30000);

// =============================================================================
// ERROR HANDLING
// =============================================================================

window.addEventListener('error', function(event) {
    console.error('Global error caught:', event.error);
    showNotification('An unexpected error occurred. Please refresh the page.', 'error');
});

window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showNotification('A network error occurred. Please check your connection.', 'error');
});

// =============================================================================
// INITIALIZATION COMPLETE
// =============================================================================

console.log("✅ ENHANCED BLUE CARBON MRV PLATFORM LOADED SUCCESSFULLY!");
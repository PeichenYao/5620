// Admin Panel JavaScript
class AdminPanel {
    constructor() {
        this.currentUser = null;
        this.products = [];
        this.selectedImageData = null;
        this.generatedFeatures = null;
        this.generatedDescription = null;
        this.notificationCount = 0;
        this.notificationInterval = null;

        this.init();
    }

    async init() {
        await this.checkAuth();
        this.setupEventListeners();
        await this.loadProducts();

        // Start message polling for merchants
        if (this.currentUser && this.currentUser.user_type === 'merchant') {
            this.startMessagePolling();
        }
    }

    async checkAuth() {
        try {
            const response = await fetch('/api/me');
            const data = await response.json();

            if (data.success) {
                this.currentUser = data.user;

                // Check if user is merchant
                if (this.currentUser.user_type !== 'merchant') {
                    alert('Access denied. This page is only for merchants.');
                    window.location.href = '/';
                    return;
                }

                this.updateUI();
            } else {
                // Redirect to login if not authenticated
                window.location.href = '/login';
            }
        } catch (error) {
            console.error('Auth check failed:', error);
            window.location.href = '/login';
        }
    }

    updateUI() {
        const userName = document.getElementById('userName');
        const userType = document.getElementById('userType');
        const authLoading = document.getElementById('authLoading');
        const authButtons = document.getElementById('authButtons');
        const userMenu = document.getElementById('userMenu');
        const profileLink = document.getElementById('profileLink');
        const adminPanelLink = document.getElementById('adminPanelLink');
        const merchantChatLink = document.getElementById('merchantChatLink');

        if (authLoading) authLoading.style.display = 'none';
        if (authButtons) authButtons.style.display = 'none';

        if (userName) userName.textContent = this.currentUser.username;
        if (userType) {
            userType.textContent = this.currentUser.user_type;
            userType.className = `user-type ${this.currentUser.user_type}`;
        }

        if (profileLink) profileLink.style.display = 'block';
        if (adminPanelLink && this.currentUser.user_type === 'merchant') {
            adminPanelLink.style.display = 'flex';
        }
        if (merchantChatLink && this.currentUser.user_type === 'merchant') {
            merchantChatLink.style.display = 'flex';
        }
        if (userMenu) userMenu.style.display = 'flex';
    }

    setupEventListeners() {
        // Modal controls
        const modal = document.getElementById('productModal');
        const closeBtn = document.getElementById('closeModal');
        const cancelBtn = document.getElementById('cancelBtn');

        // Upload product buttons
        const uploadBtn = document.getElementById('uploadProductBtn');
        const manageBtn = document.getElementById('manageProductsBtn');
        const addNewBtn = document.getElementById('addNewProductBtn');
        const emptyStateBtn = document.getElementById('emptyStateAddBtn');
        const complaintDashboardBtn = document.getElementById('complaintDashboardBtn');

        // Complaints modal controls
        const closeComplaintsModalBtn = document.getElementById('closeComplaintsModal');
        const refreshComplaintsBtn = document.getElementById('refreshComplaints');

        // Image upload
        const imageUploadArea = document.getElementById('imageUploadArea');
        const productImage = document.getElementById('productImage');

        // Form controls
        const analyzeBtn = document.getElementById('analyzeImageBtn');
        const generateBtn = document.getElementById('generateDescBtn');
        const regenerateBtn = document.getElementById('regenerateDescBtn');
        const approveBtn = document.getElementById('approveDescBtn');
        const productForm = document.getElementById('productForm');

        // Modal close events
        if (closeBtn) closeBtn.addEventListener('click', () => this.closeModal());
        if (cancelBtn) cancelBtn.addEventListener('click', () => this.closeModal());

        // Close modal when clicking outside
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                this.closeModal();
            }

            // Close complaints modal when clicking outside
            const complaintsModal = document.getElementById('complaintsModal');
            if (complaintsModal && e.target === complaintsModal) {
                this.closeComplaintsModal();
            }

            // Close complaint detail modal when clicking outside
            const complaintDetailModal = document.getElementById('complaintDetailModal');
            if (complaintDetailModal && e.target === complaintDetailModal) {
                this.closeComplaintDetailModal();
            }
        });

        // Upload product buttons
        if (uploadBtn) uploadBtn.addEventListener('click', () => this.openModal());
        if (manageBtn) manageBtn.addEventListener('click', () => this.scrollToProducts());
        if (addNewBtn) addNewBtn.addEventListener('click', () => this.openModal());
        if (emptyStateBtn) emptyStateBtn.addEventListener('click', () => this.openModal());
        if (complaintDashboardBtn) complaintDashboardBtn.addEventListener('click', () => this.openComplaintDashboard());

        // Complaints modal events
        if (closeComplaintsModalBtn) closeComplaintsModalBtn.addEventListener('click', () => this.closeComplaintsModal());
        if (refreshComplaintsBtn) refreshComplaintsBtn.addEventListener('click', () => this.loadUnsolvedComplaints());

        // Complaint detail modal events
        const closeComplaintDetailModalBtn = document.getElementById('closeComplaintDetailModal');
        if (closeComplaintDetailModalBtn) closeComplaintDetailModalBtn.addEventListener('click', () => this.closeComplaintDetailModal());

        // Image upload
        if (imageUploadArea) {
            imageUploadArea.addEventListener('click', () => productImage.click());
            imageUploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
            imageUploadArea.addEventListener('drop', (e) => this.handleDrop(e));
        }

        if (productImage) {
            productImage.addEventListener('change', (e) => this.handleImageSelect(e));
        }

        // Analysis buttons
        if (analyzeBtn) analyzeBtn.addEventListener('click', () => this.analyzeImage());
        if (generateBtn) generateBtn.addEventListener('click', () => this.generateDescription());
        if (regenerateBtn) regenerateBtn.addEventListener('click', () => this.generateDescription());
        if (approveBtn) approveBtn.addEventListener('click', () => this.approveAndSave());

        // Form submission
        if (productForm) {
            productForm.addEventListener('submit', (e) => this.handleFormSubmit(e));
        }

        // Analytics button
        const analyticsBtn = document.getElementById('analyticsBtn');
        if (analyticsBtn) {
            analyticsBtn.addEventListener('click', () => {
                alert('Analytics feature coming soon!');
            });
        }
    }

    openModal() {
        const modal = document.getElementById('productModal');
        modal.style.display = 'block';
        this.resetForm();
    }

    closeModal() {
        const modal = document.getElementById('productModal');
        modal.style.display = 'none';
        this.resetForm();
    }

    openComplaintDashboard() {
        // Open complaints modal
        this.openComplaintsModal();
    }

    openComplaintsModal() {
        const modal = document.getElementById('complaintsModal');
        if (modal) {
            modal.style.display = 'block';
            this.loadUnsolvedComplaints();
        }
    }

    closeComplaintsModal() {
        const modal = document.getElementById('complaintsModal');
        if (modal) {
            modal.style.display = 'none';
        }
    }

    async loadUnsolvedComplaints() {
        const loading = document.getElementById('complaintsLoading');
        const list = document.getElementById('complaintsList');
        const empty = document.getElementById('complaintsEmpty');
        const totalComplaints = document.getElementById('totalComplaints');
        const criticalComplaints = document.getElementById('criticalComplaints');
        const avgScore = document.getElementById('avgScore');

        try {
            // Show loading state
            if (loading) loading.style.display = 'block';
            if (list) list.style.display = 'none';
            if (empty) empty.style.display = 'none';

            const response = await fetch('/api/complaints/unsolved');
            const data = await response.json();

            if (data.success) {
                const complaints = data.complaints;
                this.displayComplaints(complaints);
                this.updateComplaintsStats(complaints);
            } else {
                throw new Error(data.message || 'Failed to load complaints');
            }
        } catch (error) {
            console.error('Load complaints error:', error);
            if (list) {
                list.innerHTML = '<div class="complaint-error">Failed to load complaints: ' + error.message + '</div>';
                list.style.display = 'block';
            }
        } finally {
            if (loading) loading.style.display = 'none';
        }
    }

    displayComplaints(complaints) {
        const list = document.getElementById('complaintsList');
        const empty = document.getElementById('complaintsEmpty');

        if (!complaints || complaints.length === 0) {
            if (list) list.style.display = 'none';
            if (empty) empty.style.display = 'block';
            return;
        }

        if (list) {
            list.style.display = 'block';
            list.innerHTML = complaints.map(complaint => this.createComplaintHTML(complaint)).join('');
        }

        if (empty) empty.style.display = 'none';
    }

    createComplaintHTML(complaint) {
        const scoreClass = this.getScoreClass(complaint.score);
        const urgencyClass = this.getUrgencyClass(complaint.urgency_score);

        return `
            <div class="complaint-item ${scoreClass}" onclick="adminPanel.openComplaintDetailModal(${JSON.stringify(complaint).replace(/"/g, '&quot;')})">
                <div class="complaint-header">
                    <div class="complaint-info">
                        <span class="complaint-id">ID: ${complaint.uuid.substring(0, 8)}</span>
                        <span class="complaint-date">${new Date(complaint.created_at).toLocaleDateString('en-AU', { timeZone: 'Australia/Sydney' })}</span>
                    </div>
                    <div class="complaint-score" data-score="${complaint.score}">
                        Score: ${complaint.score}
                    </div>
                </div>

                <div class="complaint-content">
                    <div class="complaint-product">Product: ${complaint.product_name || 'Unknown'}</div>
                    <div class="complaint-text">${complaint.complaint_text}</div>
                </div>

                <div class="complaint-meta">
                    <span class="complaint-urgency ${urgencyClass}">${complaint.urgency || 'Unknown'}</span>
                    <span class="complaint-category">${complaint.category || 'General'}</span>
                </div>

                <div class="complaint-actions">
                    <button class="btn-solve" onclick="event.stopPropagation(); adminPanel.solveComplaint('${complaint.uuid}')">
                        Mark as Solved
                    </button>
                </div>
            </div>
        `;
    }

    getScoreClass(score) {
        if (score >= 10) return 'score-critical';
        if (score >= 8) return 'score-high';
        if (score >= 6) return 'score-medium';
        if (score >= 4) return 'score-low';
        return 'score-minor';
    }

    getUrgencyClass(urgencyScore) {
        if (urgencyScore >= 4) return 'urgency-critical';
        if (urgencyScore >= 3) return 'urgency-high';
        if (urgencyScore >= 2) return 'urgency-medium';
        return 'urgency-low';
    }

    updateComplaintsStats(complaints) {
        const totalComplaints = document.getElementById('totalComplaints');
        const criticalComplaints = document.getElementById('criticalComplaints');
        const avgScore = document.getElementById('avgScore');

        if (!complaints || complaints.length === 0) {
            if (totalComplaints) totalComplaints.textContent = '0';
            if (criticalComplaints) criticalComplaints.textContent = '0';
            if (avgScore) avgScore.textContent = '0';
            return;
        }

        const total = complaints.length;
        const critical = complaints.filter(c => c.score >= 10).length;
        const average = complaints.reduce((sum, c) => sum + c.score, 0) / total;

        if (totalComplaints) totalComplaints.textContent = total;
        if (criticalComplaints) criticalComplaints.textContent = critical;
        if (avgScore) avgScore.textContent = average.toFixed(1);
    }

    async solveComplaint(complaintId) {
        // Show confirmation modal instead of alert
        if (!await this.showConfirmDialog('Are you sure you want to mark this complaint as solved?')) {
            return;
        }

        try {
            const response = await fetch(`/api/complaints/${complaintId}/solve`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();

            if (data.success) {
                // Reload complaints list
                await this.loadUnsolvedComplaints();
                // Show success message
                this.showNotification('Complaint marked as solved successfully!', 'success');
            } else {
                throw new Error(data.message || 'Failed to solve complaint');
            }
        } catch (error) {
            console.error('Solve complaint error:', error);
            this.showNotification('Failed to solve complaint: ' + error.message, 'error');
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            border-radius: 6px;
            color: white;
            font-weight: 500;
            z-index: 10000;
            animation: slideIn 0.3s ease;
            ${type === 'success' ? 'background-color: #28a745;' : ''}
            ${type === 'error' ? 'background-color: #dc3545;' : ''}
            ${type === 'info' ? 'background-color: #007bff;' : ''}
        `;

        // Add animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
        `;
        document.head.appendChild(style);

        // Show notification
        document.body.appendChild(notification);

        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideIn 0.3s ease reverse';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }

    showConfirmDialog(message) {
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.style.cssText = `
                display: block;
                position: fixed;
                z-index: 10000;
                left: 0;
                top: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0,0,0,0.5);
            `;

            const modalContent = document.createElement('div');
            modalContent.className = 'modal-content';
            modalContent.style.cssText = `
                background-color: white;
                margin: 15% auto;
                padding: 20px;
                border-radius: 8px;
                width: 400px;
                max-width: 90%;
                text-align: center;
                box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            `;

            modalContent.innerHTML = `
                <h3 style="margin-top: 0;">Confirm Action</h3>
                <p style="margin: 20px 0;">${message}</p>
                <div style="display: flex; gap: 10px; justify-content: center;">
                    <button class="btn-primary" id="confirmYes" style="margin: 0;">Yes</button>
                    <button class="btn-secondary" id="confirmNo" style="margin: 0; background: #6c757d;">No</button>
                </div>
            `;

            modal.appendChild(modalContent);
            document.body.appendChild(modal);

            const yesBtn = document.getElementById('confirmYes');
            const noBtn = document.getElementById('confirmNo');

            const cleanup = () => {
                document.body.removeChild(modal);
            };

            yesBtn.onclick = () => {
                cleanup();
                resolve(true);
            };

            noBtn.onclick = () => {
                cleanup();
                resolve(false);
            };

            // Close on background click
            modal.onclick = (e) => {
                if (e.target === modal) {
                    cleanup();
                    resolve(false);
                }
            };
        });
    }

    openComplaintDetailModal(complaint) {
        const modal = document.getElementById('complaintDetailModal');
        const content = document.getElementById('complaintDetailContent');

        if (!modal || !content) return;

        const scoreClass = this.getScoreClass(complaint.score);
        const urgencyClass = this.getUrgencyClass(complaint.urgency_score || 1);

        content.innerHTML = `
            <div class="complaint-detail-item ${scoreClass}" style="padding: 20px; border-radius: 8px; margin-bottom: 15px;">
                <div class="complaint-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <div>
                        <div style="font-size: 0.9rem; color: #666; margin-bottom: 5px;">
                            <strong>ID:</strong> ${complaint.uuid.substring(0, 8)}
                            <span style="margin-left: 15px;"><strong>Date:</strong> ${new Date(complaint.created_at).toLocaleDateString('en-AU', { timeZone: 'Australia/Sydney' })}</span>
                        </div>
                        <h4 style="margin: 0; color: #333;">${complaint.product_name || 'Unknown Product'}</h4>
                    </div>
                    <div class="complaint-score" style="background: rgba(255,255,255,0.3); color: white; padding: 8px 12px; border-radius: 15px; font-weight: bold;">
                        Score: ${complaint.score}
                    </div>
                </div>

                <div style="margin-bottom: 15px;">
                    <div style="font-weight: bold; margin-bottom: 5px; color: #555;">Customer:</div>
                    <div>${complaint.customer_name || 'Anonymous'}</div>
                </div>

                <div style="margin-bottom: 15px;">
                    <div style="font-weight: bold; margin-bottom: 5px; color: #555;">Complaint Details:</div>
                    <div style="line-height: 1.5; color: #333;">${complaint.complaint_text}</div>
                </div>

                <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px;">
                    <span class="complaint-urgency ${urgencyClass}" style="padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; background: rgba(255,255,255,0.2);">
                        ${complaint.urgency || 'Unknown'} Urgency
                    </span>
                    <span style="padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; background: rgba(255,255,255,0.2); color: inherit;">
                        ${complaint.category || 'General'}
                    </span>
                </div>

                <div style="display: flex; gap: 10px;">
                    <button class="btn-primary" onclick="adminPanel.solveComplaintFromDetail('${complaint.uuid}')">
                        Mark as Solved
                    </button>
                    <button class="btn-secondary" onclick="adminPanel.closeComplaintDetailModal()" style="background: #6c757d;">
                        Close
                    </button>
                </div>
            </div>
        `;

        modal.style.display = 'block';
    }

    closeComplaintDetailModal() {
        const modal = document.getElementById('complaintDetailModal');
        if (modal) {
            modal.style.display = 'none';
        }
    }

    async solveComplaintFromDetail(complaintId) {
        this.closeComplaintDetailModal();
        await this.solveComplaint(complaintId);
    }

    resetForm() {
        const form = document.getElementById('productForm');
        if (form) form.reset();

        // Reset image preview
        const imagePreview = document.getElementById('imagePreview');
        const uploadPlaceholder = document.getElementById('uploadPlaceholder');
        const imageUploadArea = document.getElementById('imageUploadArea');

        if (imagePreview) imagePreview.style.display = 'none';
        if (uploadPlaceholder) uploadPlaceholder.style.display = 'block';
        if (imageUploadArea) imageUploadArea.classList.remove('has-image');

        // Reset buttons and states
        this.selectedImageData = null;
        this.generatedFeatures = null;
        this.generatedDescription = null;

        this.updateButtonStates();
    }

    handleDragOver(e) {
        e.preventDefault();
        e.stopPropagation();
        e.currentTarget.style.borderColor = '#667eea';
    }

    handleDrop(e) {
        e.preventDefault();
        e.stopPropagation();

        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].type.startsWith('image/')) {
            this.handleImageFile(files[0]);
        }

        e.currentTarget.style.borderColor = '#e9ecef';
    }

    handleImageSelect(e) {
        const file = e.target.files[0];
        if (file && file.type.startsWith('image/')) {
            this.handleImageFile(file);
        }
    }

    handleImageFile(file) {
        if (file.size > 10 * 1024 * 1024) { // 10MB limit
            alert('File size must be less than 10MB');
            return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
            this.selectedImageData = e.target.result;
            this.displayImagePreview(e.target.result);
            this.updateButtonStates();
        };
        reader.readAsDataURL(file);
    }

    displayImagePreview(imageSrc) {
        const imagePreview = document.getElementById('imagePreview');
        const uploadPlaceholder = document.getElementById('uploadPlaceholder');
        const imageUploadArea = document.getElementById('imageUploadArea');

        if (imagePreview) {
            imagePreview.src = imageSrc;
            imagePreview.style.display = 'block';
        }
        if (uploadPlaceholder) uploadPlaceholder.style.display = 'none';
        if (imageUploadArea) imageUploadArea.classList.add('has-image');
    }

    updateButtonStates() {
        const analyzeBtn = document.getElementById('analyzeImageBtn');
        const generateBtn = document.getElementById('generateDescBtn');
        const saveBtn = document.getElementById('saveBtn');
        const descActions = document.getElementById('descriptionActions');

        // Analyze button enabled when image is selected
        if (analyzeBtn) analyzeBtn.disabled = !this.selectedImageData;

        // Generate button enabled when features are available
        if (generateBtn) generateBtn.disabled = !this.generatedFeatures;

        // Save button enabled when description is approved
        if (saveBtn) saveBtn.disabled = !this.generatedDescription;

        // Description actions shown when description is generated
        if (descActions) descActions.style.display = this.generatedDescription ? 'flex' : 'none';
    }

    async analyzeImage() {
        if (!this.selectedImageData) {
            alert('Please select an image first');
            return;
        }

        const analyzeBtn = document.getElementById('analyzeImageBtn');
        const analyzeStatus = document.getElementById('analyzeStatus');

        try {
            analyzeBtn.disabled = true;
            analyzeBtn.textContent = 'Analyzing...';
            if (analyzeStatus) analyzeStatus.textContent = 'Analyzing image...';

            const response = await fetch('/api/analyze-image', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    image_data: this.selectedImageData
                })
            });

            const data = await response.json();

            if (data.success) {
                this.generatedFeatures = data.features;
                const featuresTextarea = document.getElementById('productFeatures');
                if (featuresTextarea) {
                    featuresTextarea.value = JSON.stringify(this.generatedFeatures, null, 2);
                }

                if (analyzeStatus) analyzeStatus.textContent = 'Analysis complete!';
                this.updateButtonStates();
            } else {
                throw new Error(data.message || 'Image analysis failed');
            }
        } catch (error) {
            console.error('Image analysis error:', error);
            alert('Failed to analyze image: ' + error.message);
            if (analyzeStatus) analyzeStatus.textContent = 'Analysis failed';
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyze Image';
        }
    }

    async generateDescription() {
        const productName = document.getElementById('productName').value;
        const productPrice = document.getElementById('productPrice').value;

        if (!productName || !productPrice || !this.generatedFeatures) {
            alert('Please fill in product name and price, and analyze the image first');
            return;
        }

        const generateBtn = document.getElementById('generateDescBtn');
        const generateStatus = document.getElementById('generateStatus');

        try {
            generateBtn.disabled = true;
            generateBtn.textContent = 'Generating...';
            if (generateStatus) generateStatus.textContent = 'Generating description...';

            const response = await fetch('/api/generate-seo-description', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name: productName,
                    price: parseFloat(productPrice),
                    features: this.generatedFeatures
                })
            });

            const data = await response.json();

            if (data.success) {
                this.generatedDescription = data.description;
                const descriptionTextarea = document.getElementById('productDescription');
                if (descriptionTextarea) {
                    descriptionTextarea.value = this.generatedDescription;
                }

                if (generateStatus) generateStatus.textContent = 'Description generated!';
                this.updateButtonStates();
            } else {
                throw new Error(data.message || 'Description generation failed');
            }
        } catch (error) {
            console.error('Description generation error:', error);
            alert('Failed to generate description: ' + error.message);
            if (generateStatus) generateStatus.textContent = 'Generation failed';
        } finally {
            generateBtn.disabled = false;
            generateBtn.textContent = 'Generate SEO Description';
        }
    }

    async approveAndSave() {
        if (!this.generatedDescription) {
            alert('No description to approve');
            return;
        }

        // Enable the save button and submit form
        const saveBtn = document.getElementById('saveBtn');
        if (saveBtn) {
            saveBtn.disabled = false;
        }

        // Submit the form
        const form = document.getElementById('productForm');
        if (form) {
            form.dispatchEvent(new Event('submit'));
        }
    }

    async handleFormSubmit(e) {
        e.preventDefault();

        if (!this.generatedDescription) {
            alert('Please generate and approve a description first');
            return;
        }

        const formData = {
            name: document.getElementById('productName').value,
            price: parseFloat(document.getElementById('productPrice').value),
            category: document.getElementById('productCategory').value || 'Uncategorized',
            brand: document.getElementById('productBrand').value || '',
            image_data: this.selectedImageData,
            features: this.generatedFeatures,
            description: this.generatedDescription
        };

        const saveBtn = document.getElementById('saveBtn');
        const originalText = saveBtn.textContent;

        try {
            saveBtn.disabled = true;
            saveBtn.textContent = 'Saving...';

            const response = await fetch('/api/upload-product', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (data.success) {
                showSuccessModal('Product uploaded successfully!');
                this.closeModal();
                await this.loadProducts(); // Reload products
            } else {
                throw new Error(data.message || 'Failed to upload product');
            }
        } catch (error) {
            console.error('Upload error:', error);
            alert('Failed to upload product: ' + error.message);
        } finally {
            saveBtn.disabled = false;
            saveBtn.textContent = originalText;
        }
    }

    async loadProducts() {
        const loading = document.getElementById('productsLoading');
        const grid = document.getElementById('productsGrid');
        const emptyState = document.getElementById('emptyState');

        try {
            if (loading) loading.style.display = 'block';
            if (grid) grid.style.display = 'none';
            if (emptyState) emptyState.style.display = 'none';

            const response = await fetch('/api/merchant-products');
            const data = await response.json();

            if (data.success) {
                this.products = data.products;
                this.displayProducts();
            } else {
                throw new Error(data.message || 'Failed to load products');
            }
        } catch (error) {
            console.error('Load products error:', error);
            alert('Failed to load products: ' + error.message);
        } finally {
            if (loading) loading.style.display = 'none';
        }
    }

    displayProducts() {
        const grid = document.getElementById('productsGrid');
        const emptyState = document.getElementById('emptyState');

        if (this.products.length === 0) {
            if (grid) grid.style.display = 'none';
            if (emptyState) emptyState.style.display = 'block';
            return;
        }

        if (grid) {
            grid.style.display = 'grid';
            grid.innerHTML = this.products.map(product => `
                <div class="product-card">
                    <!-- Product image removed to prevent 404 errors -->
                    <div class="product-info">
                        <div class="product-name">${product.name}</div>
                        <div class="product-price">$${product.price}</div>
                        <div class="product-category">${product.category}</div>
                        <div class="product-actions">
                            <button class="btn-small btn-edit" onclick="adminPanel.editProduct(${product.id})">Edit</button>
                            <button class="btn-small btn-delete" onclick="adminPanel.deleteProduct(${product.id})">Delete</button>
                        </div>
                    </div>
                </div>
            `).join('');
        }

        if (emptyState) emptyState.style.display = 'none';
    }

    scrollToProducts() {
        const section = document.getElementById('productsSection');
        if (section) {
            section.scrollIntoView({ behavior: 'smooth' });
        }
    }

    editProduct(productId) {
        alert('Edit product feature coming soon! Product ID: ' + productId);
    }

    async deleteProduct(productId) {
        if (!confirm('Are you sure you want to delete this product?')) {
            return;
        }

        try {
            const response = await fetch(`/api/products/${productId}`, {
                method: 'DELETE'
            });

            const data = await response.json();

            if (data.success) {
                alert('Product deleted successfully');
                await this.loadProducts();
            } else {
                throw new Error(data.message || 'Failed to delete product');
            }
        } catch (error) {
            console.error('Delete error:', error);
            alert('Failed to delete product: ' + error.message);
        }
    }
}

// Initialize admin panel when page loads
let adminPanel;
document.addEventListener('DOMContentLoaded', () => {
    adminPanel = new AdminPanel();
    window.adminPanel = adminPanel; // Make it globally accessible
});

// Logout functionality
document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logoutBtn');
    const dropdownToggle = document.getElementById('dropdownToggle');
    const dropdownMenu = document.getElementById('dropdownMenu');

    if (logoutBtn) {
        logoutBtn.addEventListener('click', async () => {
            try {
                const response = await fetch('/api/logout', {
                    method: 'POST'
                });

                const data = await response.json();
                if (data.success) {
                    window.location.href = '/';
                }
            } catch (error) {
                console.error('Logout error:', error);
            }
        });
    }

    // Dropdown toggle
    if (dropdownToggle && dropdownMenu) {
        dropdownToggle.addEventListener('click', () => {
            dropdownMenu.classList.toggle('show');
        });

        // Close dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (!dropdownToggle.contains(e.target) && !dropdownMenu.contains(e.target)) {
                dropdownMenu.classList.remove('show');
            }
        });
    }
});

// Global success modal functions
function showSuccessModal(message) {
    const modal = document.getElementById('successModal');
    const messageElement = document.getElementById('successMessage');

    if (modal && messageElement) {
        messageElement.textContent = message || 'Product uploaded successfully!';
        modal.style.display = 'block';

        // Add event listener to close on background click
        modal.addEventListener('click', function(event) {
            if (event.target === modal) {
                closeSuccessModal();
            }
        });

        // Auto-close after 3 seconds
        setTimeout(() => {
            closeSuccessModal();
        }, 3000);
    }
}

function closeSuccessModal() {
    const modal = document.getElementById('successModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

// Message notification methods for AdminPanel class
AdminPanel.prototype.startMessagePolling = function() {
    // Check for new messages every 30 seconds
    this.notificationInterval = setInterval(() => {
        this.checkNewMessages();
    }, 30000);

    // Initial check
    this.checkNewMessages();
};

AdminPanel.prototype.checkNewMessages = async function() {
    try {
        const response = await fetch('/api/merchant/notifications');
        const data = await response.json();

        if (data.success && data.notifications) {
            const newCount = data.notifications.filter(n => !n.merchant_notified).length;

            // Update badge in dropdown menu
            this.updateMessageBadge(newCount);

            if (newCount > this.notificationCount) {
                this.notificationCount = newCount;
                this.showNewMessageNotification(newCount);
            } else if (newCount === 0 && this.notificationCount > 0) {
                this.notificationCount = 0;
                this.hideMessageNotification();
            }
        }
    } catch (error) {
        console.error('Error checking new messages:', error);
    }
};

AdminPanel.prototype.showNewMessageNotification = function(count) {
    // Find or create notification element
    let notificationEl = document.getElementById('messageNotification');

    if (!notificationEl) {
        notificationEl = document.createElement('div');
        notificationEl.id = 'messageNotification';
        notificationEl.className = 'message-notification';
        notificationEl.innerHTML = `
            <div class="notification-content">
                <span class="notification-icon">💬</span>
                <span class="notification-text">You have <span id="messageCount">0</span> new messages</span>
                <button class="notification-close" onclick="adminPanel.hideMessageNotification()">×</button>
            </div>
        `;

        // Add styles
        notificationEl.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
            z-index: 10000;
            transform: translateX(400px);
            transition: transform 0.3s ease;
            max-width: 300px;
        `;

        document.body.appendChild(notificationEl);
    }

    // Update count and show notification
    const countEl = notificationEl.querySelector('#messageCount');
    if (countEl) {
        countEl.textContent = count;
    }

    notificationEl.style.transform = 'translateX(0)';
};

AdminPanel.prototype.hideMessageNotification = function() {
    const notificationEl = document.getElementById('messageNotification');
    if (notificationEl) {
        notificationEl.style.transform = 'translateX(400px)';
        setTimeout(() => {
            if (notificationEl.parentNode) {
                notificationEl.parentNode.removeChild(notificationEl);
            }
        }, 300);
    }
    this.notificationCount = 0;
};

AdminPanel.prototype.updateMessageBadge = function(count) {
    const badge = document.getElementById('messageBadge');
    if (badge) {
        if (count > 0) {
            badge.textContent = count > 99 ? '99+' : count;
            badge.style.display = 'inline-block';
        } else {
            badge.style.display = 'none';
        }
    }
};

// Clean up interval when page unloads
window.addEventListener('beforeunload', () => {
    if (window.adminPanel && window.adminPanel.notificationInterval) {
        clearInterval(window.adminPanel.notificationInterval);
    }
});
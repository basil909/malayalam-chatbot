class FileUpload {
  constructor() {
    this.maxFileSize = 5 * 1024 * 1024; // 5MB
    this.allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'application/pdf'];
    this.uploadQueue = new Map();
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
  }

  init() {
    this.dropZone = document.getElementById('dropZone');
    this.fileInput = document.getElementById('fileInput');
    this.uploadButton = document.getElementById('uploadButton');
    
    if (!this.dropZone || !this.fileInput || !this.uploadButton) {
      console.warn('File upload elements not found');
      return;
    }

    this.setupEventListeners();
  }

  setupEventListeners() {
    // File input change
    this.fileInput.addEventListener('change', (e) => {
      this.handleFiles(e.target.files);
    });

    // Drag and drop
    this.dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.stopPropagation();
      this.dropZone.classList.add('drag-over');
    });

    this.dropZone.addEventListener('dragleave', (e) => {
      e.preventDefault();
      e.stopPropagation();
      this.dropZone.classList.remove('drag-over');
    });

    this.dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      e.stopPropagation();
      this.dropZone.classList.remove('drag-over');
      this.handleFiles(e.dataTransfer.files);
    });

    // Keyboard accessibility
    this.dropZone.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        this.fileInput.click();
      }
    });
  }

  handleFiles(files) {
    Array.from(files).forEach(file => {
      if (!this.validateFile(file)) return;
      
      const upload = {
        file,
        progress: 0,
        status: 'pending'
      };
      
      this.uploadQueue.set(file.name, upload);
      this.announceFileAdded(file);
      this.uploadFile(upload);
    });
  }

  validateFile(file) {
    if (file.size > this.maxFileSize) {
      this.showError(`File ${file.name} is too large. Maximum size is 5MB.`);
      return false;
    }

    if (!this.allowedTypes.includes(file.type)) {
      this.showError(`File type ${file.type} is not allowed.`);
      return false;
    }

    return true;
  }

  async uploadFile(upload) {
    const formData = new FormData();
    formData.append('file', upload.file);

    try {
      upload.status = 'uploading';
      this.updateProgress(upload);

      const response = await fetch('/upload', {
        method: 'POST',
        body: formData,
        headers: {
          'X-Requested-With': 'XMLHttpRequest'
        }
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      upload.status = 'complete';
      upload.url = data.url;
      this.updateProgress(upload);
      this.announceUploadComplete(upload.file);

    } catch (error) {
      console.error('Upload failed:', error);
      upload.status = 'error';
      upload.error = error.message;
      this.updateProgress(upload);
      this.showError(`Failed to upload ${upload.file.name}: ${error.message}`);
    }
  }

  updateProgress(upload) {
    // Update UI progress indicator
    const progressElement = document.querySelector(`[data-file="${upload.file.name}"]`);
    if (progressElement) {
      progressElement.setAttribute('aria-valuenow', upload.progress);
      progressElement.style.width = `${upload.progress}%`;
      
      if (upload.status === 'complete') {
        progressElement.classList.add('bg-success');
      } else if (upload.status === 'error') {
        progressElement.classList.add('bg-danger');
      }
    }
  }

  showError(message) {
    // Create and show error toast
    const toast = document.createElement('div');
    toast.className = 'toast error-toast';
    toast.setAttribute('role', 'alert');
    toast.textContent = message;
    document.body.appendChild(toast);

    // Announce error for screen readers
    this.announcement.textContent = message;

    // Remove toast after delay
    setTimeout(() => {
      toast.remove();
    }, 5000);
  }

  announceFileAdded(file) {
    this.announcement.textContent = `File ${file.name} added to upload queue`;
  }

  announceUploadComplete(file) {
    this.announcement.textContent = `File ${file.name} uploaded successfully`;
  }

  destroy() {
    this.announcement.remove();
  }
}

// Create and export singleton instance
const fileUpload = new FileUpload();
export default fileUpload; 
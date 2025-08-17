class Sidebar {
  constructor() {
    this.sidebar = document.querySelector('.sidebar');
    this.overlay = document.querySelector('.sidebar-overlay');
    this.toggleButton = document.querySelector('.menu-btn');
    this.isOpen = false;
    
    // Create announcement element for screen readers
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
    
    this.init();
  }

  init() {
    // Set initial ARIA attributes
    this.sidebar.setAttribute('role', 'navigation');
    this.sidebar.setAttribute('aria-label', 'Chat history');
    this.sidebar.setAttribute('aria-hidden', 'true');
    
    this.toggleButton.setAttribute('aria-expanded', 'false');
    this.toggleButton.setAttribute('aria-controls', 'sidebar');
    
    // Add event listeners
    this.toggleButton.addEventListener('click', () => this.toggle());
    this.overlay.addEventListener('click', () => this.close());
    
    // Handle keyboard events
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.isOpen) {
        this.close();
      }
    });

    // Handle focus trap
    this.sidebar.addEventListener('keydown', (e) => {
      if (e.key === 'Tab') {
        const focusableElements = this.sidebar.querySelectorAll(
          'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );
        
        const firstFocusable = focusableElements[0];
        const lastFocusable = focusableElements[focusableElements.length - 1];
        
        if (e.shiftKey) {
          if (document.activeElement === firstFocusable) {
            lastFocusable.focus();
            e.preventDefault();
          }
        } else {
          if (document.activeElement === lastFocusable) {
            firstFocusable.focus();
            e.preventDefault();
          }
        }
      }
    });
  }

  open() {
    if (this.isOpen) return;
    
    this.isOpen = true;
    this.sidebar.classList.add('open');
    this.overlay.classList.add('open');
    
    // Update ARIA attributes
    this.sidebar.setAttribute('aria-hidden', 'false');
    this.toggleButton.setAttribute('aria-expanded', 'true');
    
    // Announce for screen readers
    this.announcement.textContent = 'Sidebar opened';
    
    // Focus first interactive element
    requestAnimationFrame(() => {
      const firstFocusable = this.sidebar.querySelector(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      );
      if (firstFocusable) firstFocusable.focus();
    });
    
    // Prevent body scroll
    document.body.style.overflow = 'hidden';
  }

  close() {
    if (!this.isOpen) return;
    
    this.isOpen = false;
    this.sidebar.classList.remove('open');
    this.overlay.classList.remove('open');
    
    // Update ARIA attributes
    this.sidebar.setAttribute('aria-hidden', 'true');
    this.toggleButton.setAttribute('aria-expanded', 'false');
    
    // Announce for screen readers
    this.announcement.textContent = 'Sidebar closed';
    
    // Return focus to toggle button
    this.toggleButton.focus();
    
    // Restore body scroll
    document.body.style.overflow = '';
  }

  toggle() {
    if (this.isOpen) {
      this.close();
    } else {
      this.open();
    }
  }

  // Clean up method
  destroy() {
    this.toggleButton.removeEventListener('click', this.toggle);
    this.overlay.removeEventListener('click', this.close);
    this.announcement.remove();
  }
}

// Create and export singleton instance
const sidebar = new Sidebar();
export default sidebar; 
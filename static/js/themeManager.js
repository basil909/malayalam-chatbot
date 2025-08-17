class ThemeManager {
  constructor() {
    this.storageKey = 'theme';
    this.defaultTheme = 'dark';
    this.currentTheme = null;
    this.callbacks = new Set();
    
    // Create theme announcement element
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
  }

  init() {
    // Check for saved theme
    const savedTheme = localStorage.getItem(this.storageKey);
    
    if (savedTheme) {
      this.setTheme(savedTheme);
    } else {
      // Check system preference
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      this.setTheme(prefersDark ? 'dark' : 'light');
    }

    // Listen for system theme changes
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', e => {
      if (!localStorage.getItem(this.storageKey)) {
        this.setTheme(e.matches ? 'dark' : 'light');
      }
    });
  }

  setTheme(theme) {
    // Prepare for transition
    document.documentElement.classList.add('theme-transition');
    
    // Update theme after a brief delay to ensure transition is applied
    requestAnimationFrame(() => {
      this.currentTheme = theme;
      document.documentElement.setAttribute('data-theme', theme);
      localStorage.setItem(this.storageKey, theme);
      
      // Announce theme change for screen readers
      this.announcement.textContent = `Theme changed to ${theme} mode`;
      
      // Notify all callbacks
      this.callbacks.forEach(callback => callback(theme));
      
      // Remove transition class after animation completes
      setTimeout(() => {
        document.documentElement.classList.remove('theme-transition');
      }, 300);
    });
  }

  toggle() {
    this.setTheme(this.currentTheme === 'dark' ? 'light' : 'dark');
  }

  // Subscribe to theme changes
  onChange(callback) {
    this.callbacks.add(callback);
    // Return unsubscribe function
    return () => this.callbacks.delete(callback);
  }

  getCurrentTheme() {
    return this.currentTheme;
  }

  // Clean up
  destroy() {
    this.callbacks.clear();
    this.announcement.remove();
  }
}

// Create and export singleton instance
const themeManager = new ThemeManager();
export default themeManager; 
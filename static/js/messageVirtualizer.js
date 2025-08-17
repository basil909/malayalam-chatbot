class MessageVirtualizer {
  constructor(container, options = {}) {
    this.container = container;
    this.options = {
      itemHeight: 100, // Estimated average height of a message
      overscan: 5, // Number of items to render outside visible area
      batchSize: 10, // Number of items to render at once
      ...options
    };
    
    this.items = [];
    this.visibleItems = new Map();
    this.observer = null;
    this.scrollHandler = null;
    this.resizeObserver = null;
    this.pendingUpdate = null;
    
    this.init();
  }

  init() {
    // Create sentinel elements for intersection observer
    this.topSentinel = document.createElement('div');
    this.bottomSentinel = document.createElement('div');
    this.topSentinel.className = 'virtualization-sentinel';
    this.bottomSentinel.className = 'virtualization-sentinel';
    
    // Set up intersection observer
    this.observer = new IntersectionObserver(
      entries => this.handleIntersection(entries),
      { rootMargin: `${this.options.overscan * this.options.itemHeight}px 0px` }
    );
    
    // Observe sentinels
    this.observer.observe(this.topSentinel);
    this.observer.observe(this.bottomSentinel);
    
    // Set up scroll handler with debounce
    this.scrollHandler = this.debounce(() => {
      this.updateVisibleItems();
    }, 100);
    
    this.container.addEventListener('scroll', this.scrollHandler);
    
    // Set up resize observer
    this.resizeObserver = new ResizeObserver(this.debounce(() => {
      this.updateVisibleItems();
    }, 100));
    
    this.resizeObserver.observe(this.container);
  }

  setItems(items) {
    this.items = items;
    this.updateContainer();
    this.updateVisibleItems();
  }

  updateContainer() {
    // Update container height to accommodate all items
    const totalHeight = this.items.length * this.options.itemHeight;
    this.container.style.height = `${totalHeight}px`;
    
    // Position sentinels
    this.topSentinel.style.position = 'absolute';
    this.topSentinel.style.top = '0';
    this.bottomSentinel.style.position = 'absolute';
    this.bottomSentinel.style.bottom = '0';
    
    this.container.appendChild(this.topSentinel);
    this.container.appendChild(this.bottomSentinel);
  }

  handleIntersection(entries) {
    entries.forEach(entry => {
      if (entry.target === this.topSentinel && entry.isIntersecting) {
        this.renderBatch('up');
      } else if (entry.target === this.bottomSentinel && entry.isIntersecting) {
        this.renderBatch('down');
      }
    });
  }

  renderBatch(direction) {
    const visibleIndexes = this.getVisibleRange();
    const start = direction === 'up' 
      ? Math.max(0, visibleIndexes.start - this.options.batchSize)
      : visibleIndexes.end;
    const end = direction === 'up'
      ? visibleIndexes.start
      : Math.min(this.items.length, visibleIndexes.end + this.options.batchSize);
    
    this.renderItems(start, end);
  }

  getVisibleRange() {
    const scrollTop = this.container.scrollTop;
    const containerHeight = this.container.clientHeight;
    
    const start = Math.floor(scrollTop / this.options.itemHeight);
    const end = Math.ceil((scrollTop + containerHeight) / this.options.itemHeight);
    
    return {
      start: Math.max(0, start - this.options.overscan),
      end: Math.min(this.items.length, end + this.options.overscan)
    };
  }

  updateVisibleItems() {
    if (this.pendingUpdate) {
      cancelAnimationFrame(this.pendingUpdate);
    }
    
    this.pendingUpdate = requestAnimationFrame(() => {
      const range = this.getVisibleRange();
      this.renderItems(range.start, range.end);
      this.pendingUpdate = null;
    });
  }

  renderItems(start, end) {
    // Remove items that are no longer visible
    for (const [index, element] of this.visibleItems.entries()) {
      if (index < start || index >= end) {
        element.remove();
        this.visibleItems.delete(index);
      }
    }
    
    // Add new visible items
    for (let i = start; i < end; i++) {
      if (!this.visibleItems.has(i) && this.items[i]) {
        const element = this.renderItem(this.items[i], i);
        this.visibleItems.set(i, element);
        this.container.appendChild(element);
      }
    }
  }

  renderItem(item, index) {
    const element = document.createElement('div');
    element.style.position = 'absolute';
    element.style.top = `${index * this.options.itemHeight}px`;
    element.style.width = '100%';
    
    // Call user-provided render function if available
    if (this.options.renderItem) {
      this.options.renderItem(item, element);
    } else {
      element.textContent = JSON.stringify(item);
    }
    
    return element;
  }

  scrollToIndex(index, behavior = 'auto') {
    const top = index * this.options.itemHeight;
    this.container.scrollTo({
      top,
      behavior
    });
  }

  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  }

  // Clean up method
  destroy() {
    this.observer.disconnect();
    this.resizeObserver.disconnect();
    this.container.removeEventListener('scroll', this.scrollHandler);
    this.visibleItems.clear();
    this.container.innerHTML = '';
  }
}

export default MessageVirtualizer; 
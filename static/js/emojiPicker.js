class EmojiPicker {
  constructor() {
    this.picker = null;
    this.button = null;
    this.input = null;
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
  }

  init() {
    this.button = document.getElementById('emojiBtn');
    this.input = document.getElementById('userInput');
    
    if (!this.button || !this.input) {
      console.warn('Emoji picker elements not found');
      return;
    }

    this.setupPicker();
    this.setupEventListeners();
  }

  setupPicker() {
    // Using Picmo emoji picker
    import('https://unpkg.com/picmo@latest/dist/umd/index.js').then((picmo) => {
      this.picker = picmo.createPopup({
        rootElement: document.body,
        className: 'emoji-picker',
        i18n: {
          search: 'ഇമോജി തിരയുക',
          categories: {
            search: 'തിരയൽ ഫലങ്ങൾ',
            recent: 'പതിവായി ഉപയോഗിക്കുന്നവ',
            smileys: 'സ്മൈലികൾ',
            people: 'ആളുകൾ',
            nature: 'പ്രകൃതി',
            foods: 'ഭക്ഷണം',
            activity: 'പ്രവർത്തനങ്ങൾ',
            places: 'സ്ഥലങ്ങൾ',
            objects: 'വസ്തുക്കൾ',
            symbols: 'ചിഹ്നങ്ങൾ',
            flags: 'പതാകകൾ'
          }
        },
        position: 'bottom-start'
      }, {
        triggerElement: this.button,
        referenceElement: this.button
      });

      this.picker.addEventListener('emoji:select', event => {
        this.insertEmoji(event.emoji);
      });
    }).catch(error => {
      console.error('Failed to load emoji picker:', error);
      this.button.style.display = 'none';
    });
  }

  setupEventListeners() {
    this.button.addEventListener('click', () => this.togglePicker());
    this.button.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        this.togglePicker();
      }
    });

    // Close picker when clicking outside
    document.addEventListener('click', (e) => {
      if (this.picker?.isOpen && 
          !e.target.closest('.emoji-picker') && 
          e.target !== this.button) {
        this.picker.close();
      }
    });

    // Handle keyboard navigation
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.picker?.isOpen) {
        this.picker.close();
      }
    });
  }

  togglePicker() {
    if (this.picker?.isOpen) {
      this.picker.close();
      this.announcement.textContent = 'Emoji picker closed';
    } else {
      this.picker?.open();
      this.announcement.textContent = 'Emoji picker opened';
    }
  }

  insertEmoji(emoji) {
    const start = this.input.selectionStart;
    const end = this.input.selectionEnd;
    const text = this.input.value;
    const before = text.substring(0, start);
    const after = text.substring(end, text.length);
    
    this.input.value = before + emoji + after;
    this.input.selectionStart = this.input.selectionEnd = start + emoji.length;
    this.input.focus();
    
    this.announcement.textContent = `Inserted emoji ${emoji}`;
    
    // Trigger input event for any listeners
    this.input.dispatchEvent(new Event('input', { bubbles: true }));
  }

  destroy() {
    this.picker?.destroy();
    this.announcement.remove();
  }
}

// Create and export singleton instance
const emojiPicker = new EmojiPicker();
export default emojiPicker; 
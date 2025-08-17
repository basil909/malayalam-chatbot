class MalayalamKeyboard {
  constructor() {
    this.transliterationMap = {
      'a': 'അ', 'aa': 'ആ', 'i': 'ഇ', 'ii': 'ഈ',
      'u': 'ഉ', 'uu': 'ഊ', 'e': 'എ', 'ee': 'ഏ',
      'ai': 'ഐ', 'o': 'ഒ', 'oo': 'ഓ', 'au': 'ഔ',
      'k': 'ക്', 'kh': 'ഖ്', 'g': 'ഗ്', 'gh': 'ഘ്',
      'ng': 'ങ്', 'ch': 'ച്', 'chh': 'ഛ്', 'j': 'ജ്',
      'jh': 'ഝ്', 'nj': 'ഞ്', 't': 'ട്', 'th': 'ഠ്',
      'd': 'ഡ്', 'dh': 'ഢ്', 'n': 'ൻ', 'th': 'ത്',
      'thh': 'ഥ്', 'd': 'ദ്', 'dh': 'ധ്', 'n': 'ന്',
      'p': 'പ്', 'ph': 'ഫ്', 'b': 'ബ്', 'bh': 'ഭ്',
      'm': 'മ്', 'y': 'യ്', 'r': 'ര്', 'l': 'ല്',
      'v': 'വ്', 'sh': 'ശ്', 'sh': 'ഷ്', 's': 'സ്',
      'h': 'ഹ്', 'L': 'ള്', 'zh': 'ഴ്', 'R': 'റ്'
    };
    
    this.vowelSigns = {
      'a': '', 'aa': 'ാ', 'i': 'ി', 'ii': 'ീ',
      'u': 'ു', 'uu': 'ൂ', 'e': 'െ', 'ee': 'േ',
      'ai': 'ൈ', 'o': 'ൊ', 'oo': 'ോ', 'au': 'ൗ'
    };
    
    this.input = null;
    this.buffer = '';
    this.suggestion = document.createElement('div');
    this.suggestion.className = 'transliteration-suggestion';
    document.body.appendChild(this.suggestion);
  }

  init(inputElement) {
    this.input = inputElement;
    this.setupEventListeners();
  }

  setupEventListeners() {
    this.input.addEventListener('input', () => this.handleInput());
    this.input.addEventListener('keydown', (e) => this.handleKeydown(e));
    
    // Close suggestions on click outside
    document.addEventListener('click', (e) => {
      if (!e.target.closest('.transliteration-suggestion')) {
        this.hideSuggestions();
      }
    });
  }

  handleInput() {
    const cursorPos = this.input.selectionStart;
    const textBeforeCursor = this.input.value.slice(0, cursorPos);
    const words = textBeforeCursor.split(/\s+/);
    this.buffer = words[words.length - 1];

    if (this.buffer) {
      this.showSuggestions();
    } else {
      this.hideSuggestions();
    }
  }

  handleKeydown(e) {
    if (e.key === 'Enter' && this.suggestion.style.display === 'block') {
      e.preventDefault();
      this.applyTransliteration();
    } else if (e.key === 'Escape') {
      this.hideSuggestions();
    } else if (e.key === 'Tab' && this.suggestion.style.display === 'block') {
      e.preventDefault();
      this.applyTransliteration();
    }
  }

  showSuggestions() {
    const suggestions = this.getSuggestions();
    if (suggestions.length === 0) {
      this.hideSuggestions();
      return;
    }

    this.suggestion.innerHTML = suggestions
      .map(s => `<div class="suggestion-item" onclick="malayalamKeyboard.applySuggestion('${s}')">${s}</div>`)
      .join('');

    const inputRect = this.input.getBoundingClientRect();
    this.suggestion.style.display = 'block';
    this.suggestion.style.top = `${inputRect.bottom + window.scrollY}px`;
    this.suggestion.style.left = `${inputRect.left}px`;
    this.suggestion.style.width = `${inputRect.width}px`;
  }

  hideSuggestions() {
    this.suggestion.style.display = 'none';
  }

  getSuggestions() {
    const suggestions = [];
    const pattern = this.buffer.toLowerCase();

    // Check consonants
    for (const [roman, malayalam] of Object.entries(this.transliterationMap)) {
      if (roman.startsWith(pattern)) {
        suggestions.push(malayalam);
      }
    }

    // Check vowel combinations
    if (this.buffer.length > 1) {
      const lastChar = this.buffer[this.buffer.length - 1];
      const base = this.buffer.slice(0, -1);
      
      if (this.transliterationMap[base]) {
        for (const [vowel, sign] of Object.entries(this.vowelSigns)) {
          if (vowel.startsWith(lastChar)) {
            const combined = this.transliterationMap[base].slice(0, -1) + sign;
            suggestions.push(combined);
          }
        }
      }
    }

    return suggestions.slice(0, 5); // Limit to 5 suggestions
  }

  applySuggestion(text) {
    const cursorPos = this.input.selectionStart;
    const textBeforeCursor = this.input.value.slice(0, cursorPos);
    const textAfterCursor = this.input.value.slice(cursorPos);
    const words = textBeforeCursor.split(/\s+/);
    
    words[words.length - 1] = text;
    
    this.input.value = words.join(' ') + textAfterCursor;
    this.input.selectionStart = this.input.selectionEnd = 
      cursorPos - this.buffer.length + text.length;
    
    this.buffer = '';
    this.hideSuggestions();
    this.input.focus();
  }

  applyTransliteration() {
    if (this.suggestion.firstChild) {
      this.applySuggestion(this.suggestion.firstChild.textContent);
    }
  }

  destroy() {
    this.suggestion.remove();
  }
}

// Create and export singleton instance
const malayalamKeyboard = new MalayalamKeyboard();
export default malayalamKeyboard; 
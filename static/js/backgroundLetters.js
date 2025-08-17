// Letter sets for both languages
const MALAYALAM_LETTERS = ['അ', 'ആ', 'ഇ', 'ഈ', 'ഉ', 'ഊ', 'ഋ', 'എ', 'ഏ', 'ഐ', 'ഒ', 'ഓ', 'ഔ', 
                          'ക', 'ഖ', 'ഗ', 'ഘ', 'ങ', 'ച', 'ഛ', 'ജ', 'ഝ', 'ഞ', 'ട', 'ഠ', 'ഡ', 'ഢ', 'ണ',
                          'ത', 'ഥ', 'ദ', 'ധ', 'ന', 'പ', 'ഫ', 'ബ', 'ഭ', 'മ', 'യ', 'ര', 'ല', 'വ', 'ശ', 
                          'ഷ', 'സ', 'ഹ', 'ള', 'ഴ', 'റ'];

const ENGLISH_LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');

class BackgroundLetters {
  constructor(container, options = {}) {
    this.container = container;
    this.options = {
      totalLetters: 35,
      malayalamRatio: 0.6, // 60% Malayalam letters
      sizes: ['size-1', 'size-2', 'size-3'],
      minDelay: 0,
      maxDelay: 4,
      ...options
    };
    
    this.fragment = document.createDocumentFragment();
    this.letters = [];
  }

  getRandomPosition() {
    return {
      top: `${Math.random() * 90 + 5}%`,
      left: `${Math.random() * 90 + 5}%`
    };
  }

  getRandomSize() {
    return this.options.sizes[Math.floor(Math.random() * this.options.sizes.length)];
  }

  getRandomDelay() {
    return Math.random() * (this.options.maxDelay - this.options.minDelay) + this.options.minDelay;
  }

  getRandomLetter(isMalayalam) {
    const letterSet = isMalayalam ? MALAYALAM_LETTERS : ENGLISH_LETTERS;
    return letterSet[Math.floor(Math.random() * letterSet.length)];
  }

  createLetterElement(isMalayalam) {
    const div = document.createElement('div');
    const { top, left } = this.getRandomPosition();
    const size = this.getRandomSize();
    const delay = this.getRandomDelay();
    
    div.className = `letter ${isMalayalam ? 'malayalam' : 'english'} ${size}`;
    div.style.cssText = `
      top: ${top};
      left: ${left};
      animation-delay: ${delay}s;
    `;
    div.textContent = this.getRandomLetter(isMalayalam);
    
    // Accessibility
    div.setAttribute('aria-hidden', 'true');
    
    return div;
  }

  generate() {
    // Clear existing letters
    this.letters.forEach(letter => letter.remove());
    this.letters = [];
    
    const malayalamCount = Math.floor(this.options.totalLetters * this.options.malayalamRatio);
    const englishCount = this.options.totalLetters - malayalamCount;
    
    // Generate Malayalam letters
    for (let i = 0; i < malayalamCount; i++) {
      const letter = this.createLetterElement(true);
      this.fragment.appendChild(letter);
      this.letters.push(letter);
    }
    
    // Generate English letters
    for (let i = 0; i < englishCount; i++) {
      const letter = this.createLetterElement(false);
      this.fragment.appendChild(letter);
      this.letters.push(letter);
    }
    
    // Append all letters at once
    this.container.appendChild(this.fragment);
  }

  updateTheme(theme) {
    const textColor = getComputedStyle(document.documentElement).getPropertyValue('--text').trim();
    this.letters.forEach(letter => {
      letter.style.color = textColor;
      letter.style.opacity = '0.1';
    });
  }

  // Clean up method
  destroy() {
    this.letters.forEach(letter => letter.remove());
    this.letters = [];
  }
}

export default BackgroundLetters; 
class VoiceOutput {
  constructor() {
    this.synthesis = window.speechSynthesis;
    this.voice = null;
    this.speaking = false;
    this.queue = [];
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
  }

  async init() {
    try {
      // Wait for voices to load
      if (speechSynthesis.getVoices().length === 0) {
        await new Promise(resolve => {
          speechSynthesis.addEventListener('voiceschanged', resolve, { once: true });
        });
      }

      // Find Malayalam voice
      const voices = speechSynthesis.getVoices();
      this.voice = voices.find(voice => 
        voice.lang === 'ml-IN' || 
        voice.lang === 'ml' || 
        voice.name.toLowerCase().includes('malayalam')
      );

      // Fallback to any Indian voice if Malayalam not found
      if (!this.voice) {
        this.voice = voices.find(voice => voice.lang.startsWith('hi-') || voice.lang.startsWith('en-IN'));
      }

      if (!this.voice) {
        throw new Error('No suitable voice found for Malayalam text-to-speech');
      }

      this.setupEventListeners();
      return true;

    } catch (error) {
      console.error('Failed to initialize text-to-speech:', error);
      this.showError('Text-to-speech is not available. Please check your browser settings.');
      return false;
    }
  }

  setupEventListeners() {
    // Handle speech end
    this.synthesis.addEventListener('end', () => {
      this.speaking = false;
      this.processQueue();
    });

    // Handle errors
    this.synthesis.addEventListener('error', (event) => {
      this.speaking = false;
      console.error('Speech synthesis error:', event);
      this.showError('Failed to speak text. Please try again.');
    });
  }

  speak(text, options = {}) {
    if (!this.voice) {
      this.showError('Text-to-speech is not available');
      return;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.voice = this.voice;
    utterance.rate = options.rate || 1;
    utterance.pitch = options.pitch || 1;
    utterance.volume = options.volume || 1;

    // Add to queue if already speaking
    if (this.speaking) {
      this.queue.push(utterance);
      this.announcement.textContent = 'Added to speech queue';
      return;
    }

    this.speakUtterance(utterance);
  }

  speakUtterance(utterance) {
    try {
      this.speaking = true;
      this.synthesis.speak(utterance);
      this.announcement.textContent = 'Speaking text';

    } catch (error) {
      console.error('Failed to speak:', error);
      this.speaking = false;
      this.showError('Failed to speak text. Please try again.');
    }
  }

  processQueue() {
    if (this.queue.length > 0 && !this.speaking) {
      const nextUtterance = this.queue.shift();
      this.speakUtterance(nextUtterance);
    }
  }

  pause() {
    if (this.speaking) {
      this.synthesis.pause();
      this.speaking = false;
      this.announcement.textContent = 'Speech paused';
    }
  }

  resume() {
    if (this.synthesis.paused) {
      this.synthesis.resume();
      this.speaking = true;
      this.announcement.textContent = 'Speech resumed';
    }
  }

  stop() {
    this.synthesis.cancel();
    this.queue = [];
    this.speaking = false;
    this.announcement.textContent = 'Speech stopped';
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

  destroy() {
    this.stop();
    this.announcement.remove();
  }
}

// Create and export singleton instance
const voiceOutput = new VoiceOutput();
export default voiceOutput; 
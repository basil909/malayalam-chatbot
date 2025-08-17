class VoiceInput {
  constructor() {
    this.recognition = null;
    this.isListening = false;
    this.transcript = '';
    this.announcement = document.createElement('div');
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);
  }

  init() {
    if (!('webkitSpeechRecognition' in window)) {
      console.warn('Speech recognition not supported');
      document.getElementById('voiceBtn')?.remove();
      return;
    }

    this.recognition = new webkitSpeechRecognition();
    this.setupRecognition();
    this.setupEventListeners();
  }

  setupRecognition() {
    this.recognition.continuous = true;
    this.recognition.interimResults = true;
    this.recognition.lang = document.documentElement.lang || 'ml-IN';

    this.recognition.onstart = () => {
      this.isListening = true;
      this.updateUI();
      this.announcement.textContent = 'Voice input started';
    };

    this.recognition.onend = () => {
      this.isListening = false;
      this.updateUI();
      this.announcement.textContent = 'Voice input ended';
    };

    this.recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      this.isListening = false;
      this.updateUI();
      
      let errorMessage = 'Voice input error';
      switch (event.error) {
        case 'not-allowed':
          errorMessage = 'Please allow microphone access';
          break;
        case 'no-speech':
          errorMessage = 'No speech detected';
          break;
        case 'network':
          errorMessage = 'Network error occurred';
          break;
      }
      this.announcement.textContent = errorMessage;
    };

    this.recognition.onresult = (event) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript;
        } else {
          interimTranscript += transcript;
        }
      }

      if (finalTranscript) {
        this.transcript = finalTranscript;
        document.getElementById('userInput').value = this.transcript;
        this.announcement.textContent = 'Voice input captured';
      }
    };
  }

  setupEventListeners() {
    const voiceBtn = document.getElementById('voiceBtn');
    if (!voiceBtn) return;

    voiceBtn.addEventListener('click', () => this.toggleListening());
    voiceBtn.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        this.toggleListening();
      }
    });
  }

  toggleListening() {
    if (this.isListening) {
      this.stop();
    } else {
      this.start();
    }
  }

  start() {
    try {
      this.recognition.start();
    } catch (error) {
      console.error('Speech recognition start error:', error);
    }
  }

  stop() {
    try {
      this.recognition.stop();
    } catch (error) {
      console.error('Speech recognition stop error:', error);
    }
  }

  updateUI() {
    const voiceBtn = document.getElementById('voiceBtn');
    if (!voiceBtn) return;

    voiceBtn.setAttribute('aria-pressed', this.isListening);
    voiceBtn.classList.toggle('active', this.isListening);
    voiceBtn.title = this.isListening ? 'Stop voice input' : 'Start voice input';
  }

  destroy() {
    this.stop();
    this.announcement.remove();
  }
}

// Create and export singleton instance
const voiceInput = new VoiceInput();
export default voiceInput; 
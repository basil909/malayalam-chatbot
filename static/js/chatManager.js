class ChatManager {
  constructor() {
    this.currentChatId = null;
    this.chats = [];
    this.searchTerm = '';
    this.isOnline = navigator.onLine;
    this.virtualizer = null;
    this.announcement = document.createElement('div');
    this.reactions = ['👍', '❤️', '😊', '🎯', '👏', '🙏'];
    this.editingMessageId = null;
    this.messageBatch = [];
    this.batchTimeout = null;
    this.typingIndicator = null;
    this.offlineMessages = [];
    this.translationInProgress = false;
    
    // Set up announcement element
    this.announcement.setAttribute('aria-live', 'polite');
    this.announcement.className = 'sr-only';
    document.body.appendChild(this.announcement);

    this.init();
  }

  init() {
    // Initialize virtualizer with optimized settings
    this.virtualizer = new MessageVirtualizer(document.getElementById('chatContainer'), {
      itemHeight: 80, // Reduced from 100 for better performance
      overscan: 3, // Reduced from 5 for better performance
      batchSize: 5, // Reduced from 10 for better performance
      renderItem: this.renderMessage.bind(this)
    });

    // Initialize typing indicator
    this.typingIndicator = document.createElement('div');
    this.typingIndicator.className = 'typing-indicator';
    this.typingIndicator.innerHTML = `
      <div class="typing-dots">
        <span></span>
        <span></span>
        <span></span>
      </div>
      <div class="typing-text">Translating...</div>
    `;
    document.getElementById('chatContainer').appendChild(this.typingIndicator);

    // Load chats from storage
    this.loadChats();
    
    // Set up offline support
    this.setupOfflineSupport();
    
    // Set up message handlers
    this.setupMessageHandlers();
  }

  setupMessageHandlers() {
    // Handle typing indicators
    document.addEventListener('message', (event) => {
      const data = event.detail;
      if (data.event === 'typing') {
        if (data.time) {
          this.showTypingIndicator();
        } else {
          this.hideTypingIndicator();
        }
      }
    });
  }

  setupOfflineSupport() {
    window.addEventListener('online', () => {
      this.isOnline = true;
      this.syncOfflineMessages();
    });

    window.addEventListener('offline', () => {
      this.isOnline = false;
    });
  }

  async syncOfflineMessages() {
    if (this.offlineMessages.length > 0) {
      for (const message of this.offlineMessages) {
        await this.sendMessage(message);
      }
      this.offlineMessages = [];
    }
  }

  setupEventListeners() {
    // Search input
    document.getElementById('chatSearch').addEventListener('input', 
      this.debounce((e) => this.handleSearch(e.target.value), 300)
    );
    
    // New chat button
    document.querySelector('.new-chat-btn').addEventListener('click', 
      () => this.createNewChat()
    );
  }

  setupConnectionMonitor() {
    window.addEventListener('online', () => this.updateConnectionStatus(true));
    window.addEventListener('offline', () => this.updateConnectionStatus(false));
    this.updateConnectionStatus(navigator.onLine);
  }

  updateConnectionStatus(isOnline) {
    this.isOnline = isOnline;
    const status = document.getElementById('connectionStatus');
    status.textContent = isOnline ? 'Connected' : 'Offline - Reconnecting...';
    status.className = `connection-status ${isOnline ? 'online' : 'offline'} show`;
    
    // Announce for screen readers
    this.announcement.textContent = status.textContent;
    
    // Hide the status after 3 seconds
    setTimeout(() => {
      status.classList.remove('show');
    }, 3000);
  }

  setupFileUpload() {
    const dropZone = document.getElementById('messages');
    
    dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropZone.classList.add('drag-over');
    });
    
    dropZone.addEventListener('dragleave', () => {
      dropZone.classList.remove('drag-over');
    });
    
    dropZone.addEventListener('drop', async (e) => {
      e.preventDefault();
      dropZone.classList.remove('drag-over');
      const files = Array.from(e.dataTransfer.files);
      for (const file of files) {
        await this.handleFileUpload(file);
      }
    });
  }

  async handleFileUpload(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const response = await fetch('/upload', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) throw new Error('Upload failed');
      
      const data = await response.json();
      this.addMessage(`Uploaded: ${data.url}`, true);
    } catch (error) {
      console.error('Upload error:', error);
      this.addMessage('Failed to upload file', false);
    }
  }

  loadChats() {
    const savedChats = localStorage.getItem('chats');
    this.chats = savedChats ? JSON.parse(savedChats) : [];
    
    if (this.chats.length > 0) {
      this.loadChat(this.chats[0].id);
    } else {
      this.createNewChat();
    }
    
    this.renderChatHistory();
  }

  createNewChat() {
    const chatId = Date.now().toString();
    const newChat = {
      id: chatId,
      title: 'New Chat',
      messages: [],
      timestamp: new Date().toISOString()
    };
    
    this.chats.unshift(newChat);
    this.saveChats();
    this.loadChat(chatId);
    
    // Announce for screen readers
    this.announcement.textContent = 'New chat created';
  }

  loadChat(chatId) {
    this.currentChatId = chatId;
    
    const chat = this.chats.find(c => c.id === chatId);
    if (chat) {
      this.virtualizer.setItems(chat.messages);
      this.renderChatHistory();
    }
  }

  async sendMessage(text) {
    if (!text) return;
    
    try {
      // Add user message immediately
      this.addMessage(text, true);
      
      if (!this.isOnline) {
        this.offlineMessages.push(text);
        this.addMessage('Message will be sent when you are back online.', false);
        return;
      }
      
      // Show typing indicator
      this.showTypingIndicator();
      
      // Send to backend with timeout
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 30000); // 30 second timeout
      
      const response = await fetch('/send_message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
        signal: controller.signal
      });
      
      clearTimeout(timeout);
      
      if (!response.ok) throw new Error('Network response was not ok');
      
      const messages = await response.json();
      this.hideTypingIndicator();
      
      // Add all bot messages
      if (Array.isArray(messages)) {
        for (const msg of messages) {
          if (msg.text) {
            this.addMessage(msg.text, false);
          }
        }
      } else if (messages.response) {
        // Handle legacy single message format
        this.addMessage(messages.response, false);
      }
      
    } catch (error) {
      console.error('Error:', error);
      this.hideTypingIndicator();
      this.addMessage('Sorry, something went wrong. Please try again.', false);
    }
  }

  addMessage(text, isUser) {
    // Add to batch
    this.messageBatch.push({ 
      text, 
      isUser, 
      timestamp: new Date().toISOString(),
      type: isUser ? 'user' : 'bot',
      status: 'sent'
    });
    
    // Clear existing timeout
    if (this.batchTimeout) {
      clearTimeout(this.batchTimeout);
    }
    
    // Set new timeout
    this.batchTimeout = setTimeout(() => {
      this.processMessageBatch();
    }, 100);
  }

  processMessageBatch() {
    if (this.messageBatch.length === 0) return;

    const chat = this.chats.find(c => c.id === this.currentChatId);
    if (!chat) return;

    // Add all batched messages
    chat.messages.push(...this.messageBatch);
    
    // Update virtualizer with all messages
    this.virtualizer.setItems(chat.messages);
    
    // Save chats
    this.saveChats();
    
    // Render chat history
    this.renderChatHistory();
    
    // Scroll to bottom
    requestAnimationFrame(() => {
      this.virtualizer.scrollToIndex(chat.messages.length - 1, 'smooth');
    });
    
    // Clear batch
    this.messageBatch = [];
  }

  addReaction(messageId, reaction) {
    const chat = this.chats.find(c => c.id === this.currentChatId);
    if (!chat) return;

    const message = chat.messages.find(m => m.id === messageId);
    if (!message) return;

    if (!message.reactions[reaction]) {
      message.reactions[reaction] = 0;
    }
    message.reactions[reaction]++;
    
    this.saveChats();
    this.virtualizer.setItems(chat.messages);
    this.announcement.textContent = `Added reaction ${reaction}`;
  }

  startEditing(messageId) {
    const chat = this.chats.find(c => c.id === this.currentChatId);
    if (!chat) return;

    const message = chat.messages.find(m => m.id === messageId);
    if (!message || !message.isUser) return;

    this.editingMessageId = messageId;
    this.virtualizer.setItems(chat.messages);
    this.announcement.textContent = 'Editing message';
  }

  saveEdit(messageId, newText) {
    const chat = this.chats.find(c => c.id === this.currentChatId);
    if (!chat) return;

    const message = chat.messages.find(m => m.id === messageId);
    if (!message || !message.isUser) return;

    message.text = newText;
    message.edited = true;
    this.editingMessageId = null;
    
    this.saveChats();
    this.virtualizer.setItems(chat.messages);
    this.announcement.textContent = 'Message edited';
  }

  cancelEdit() {
    this.editingMessageId = null;
    this.virtualizer.setItems(this.chats.find(c => c.id === this.currentChatId)?.messages || []);
    this.announcement.textContent = 'Edit cancelled';
  }

  showTypingIndicator() {
    if (!this.translationInProgress) {
      this.translationInProgress = true;
      this.typingIndicator.style.display = 'flex';
      this.typingIndicator.setAttribute('aria-live', 'polite');
      this.typingIndicator.setAttribute('aria-label', 'Translation in progress');
    }
  }

  hideTypingIndicator() {
    if (this.translationInProgress) {
      this.translationInProgress = false;
      this.typingIndicator.style.display = 'none';
    }
  }

  handleSearch(term) {
    this.searchTerm = term.toLowerCase();
    this.renderChatHistory();
  }

  renderChatHistory() {
    const history = document.getElementById('chatHistory');
    if (!history) return;
    
    const filteredChats = this.searchTerm
      ? this.chats.filter(chat => 
          chat.title.toLowerCase().includes(this.searchTerm) ||
          chat.messages.some(msg => msg.text.toLowerCase().includes(this.searchTerm))
        )
      : this.chats;
    
    if (filteredChats.length === 0) {
      history.innerHTML = `
        <div class="empty-state">
          ${this.searchTerm ? 'No chats found' : 'No chats yet'}
        </div>
      `;
      return;
    }
    
    history.innerHTML = filteredChats.map(chat => `
      <div class="chat-item ${chat.id === this.currentChatId ? 'active' : ''}" 
          onclick="chatManager.loadChat('${chat.id}')">
        <div class="chat-title">${chat.title}</div>
        <div class="chat-time">${new Date(chat.timestamp).toLocaleString()}</div>
        <button class="btn btn--ghost delete-btn" 
                onclick="chatManager.deleteChat('${chat.id}', event)"
                aria-label="Delete chat">×</button>
      </div>
    `).join('');
    
    this.enableRename();
  }

  deleteChat(chatId, event) {
    event.stopPropagation();
    
    if (!confirm('Are you sure you want to delete this chat?')) return;
    
    const index = this.chats.findIndex(c => c.id === chatId);
    if (index !== -1) {
      this.chats.splice(index, 1);
      this.saveChats();
      
      if (chatId === this.currentChatId) {
        if (this.chats.length > 0) {
          this.loadChat(this.chats[0].id);
        } else {
          this.createNewChat();
        }
      }
      
      // Announce for screen readers
      this.announcement.textContent = 'Chat deleted';
    }
  }

  enableRename() {
    document.getElementById('chatHistory').querySelectorAll('.chat-title')
      .forEach(titleEl => {
        titleEl.ondblclick = () => {
          const old = titleEl.textContent;
          const input = document.createElement('input');
          input.type = 'text';
          input.value = old;
          input.className = 'chat-title';
          input.setAttribute('aria-label', 'Rename chat');
          titleEl.replaceWith(input);
          input.select();
          
          const handleRename = () => {
            const newTitle = input.value.trim() || old;
            const item = input.closest('.chat-item');
            const chat = this.chats.find(c => c.id === item.getAttribute('onclick').match(/'(.+)'/)[1]);
            chat.title = newTitle;
            this.saveChats();
            this.renderChatHistory();
            
            // Announce for screen readers
            this.announcement.textContent = 'Chat renamed';
          };
          
          input.onblur = handleRename;
          input.onkeydown = (e) => {
            if (e.key === 'Enter') {
              handleRename();
            } else if (e.key === 'Escape') {
              this.renderChatHistory();
            }
          };
        };
      });
  }

  saveChats() {
    localStorage.setItem('chats', JSON.stringify(this.chats));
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
    this.announcement.remove();
  }

  renderMessage(message, element) {
    element.className = `message ${message.type} ${message.status}`;
    
    if (message.type === 'user') {
      element.innerHTML = `
        <div class="message-content">
          <div class="message-text">${message.text}</div>
          <div class="message-time">${new Date(message.timestamp).toLocaleTimeString()}</div>
        </div>
      `;
    } else {
      // Check if it's a translation message
      const isTranslation = message.text.includes('🔤') || message.text.includes('തർജ്ജമ');
      
      element.innerHTML = `
        <div class="message-content">
          <div class="message-text ${isTranslation ? 'translation' : ''}">${message.text}</div>
          <div class="message-time">${new Date(message.timestamp).toLocaleTimeString()}</div>
        </div>
      `;
      
      if (isTranslation) {
        element.classList.add('translation-message');
      }
    }
  }
}

// Create and export singleton instance
const chatManager = new ChatManager();
export default chatManager; 
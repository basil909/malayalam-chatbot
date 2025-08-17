// Simple emoji picker implementation
class EmojiPicker extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this.emojis = [
      '😀', '😃', '😄', '😁', '😅', '😂', '🤣', '😊',
      '😇', '🙂', '🙃', '😉', '😌', '😍', '🥰', '😘',
      '😗', '😙', '😚', '😋', '😛', '😝', '😜', '🤪',
      '🤨', '🧐', '🤓', '😎', '🤩', '🥳', '😏', '😒',
      '❤️', '🧡', '💛', '💚', '💙', '💜', '🤎', '🖤',
      '👍', '👎', '👏', '🙌', '🤝', '🤗', '🤔', '🤭'
    ];
  }

  connectedCallback() {
    this.render();
    this.setupListeners();
  }

  render() {
    const style = document.createElement('style');
    style.textContent = `
      :host {
        display: block;
        background: var(--background, #fff);
        border: 1px solid var(--border-color, #ccc);
        border-radius: 4px;
        padding: 8px;
      }
      .container {
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        gap: 4px;
      }
      .emoji {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 32px;
        height: 32px;
        cursor: pointer;
        border-radius: 4px;
        transition: background-color 0.2s;
      }
      .emoji:hover {
        background: var(--button-hover-color, rgba(0, 0, 0, 0.1));
      }
    `;

    const container = document.createElement('div');
    container.className = 'container';
    container.innerHTML = this.emojis.map(emoji => 
      `<div class="emoji" data-emoji="${emoji}">${emoji}</div>`
    ).join('');

    this.shadowRoot.appendChild(style);
    this.shadowRoot.appendChild(container);
  }

  setupListeners() {
    this.shadowRoot.addEventListener('click', (e) => {
      const emoji = e.target.closest('.emoji');
      if (emoji) {
        const emojiChar = emoji.dataset.emoji;
        this.dispatchEvent(new CustomEvent('emoji-click', {
          detail: {
            emoji: emojiChar,
            unicode: emojiChar
          }
        }));
      }
    });
  }
}

// Register the custom element
customElements.define('emoji-picker', EmojiPicker); 
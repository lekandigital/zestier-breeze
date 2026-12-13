(() => {
  const icon = (body, size = 48) => `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4.05" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
  const step = `<path stroke="none" fill="url(#step-light)" d="M4 7Q4 3.8 7 3.8H8.5Q11.5 3.8 11.5 7V21L38.5 5.3Q43 2.7 43 7.8V40.3Q43 45.8 38.6 43.1L11.5 26.5V41Q11.5 44.3 8.5 44.3H7Q4 44.3 4 41Z"/> `;
  document.getElementById('player').innerHTML = `
    <img id="now-cover" src="assets/images/now-playing-cover.png" alt="">
    <span id="now-title">We Ride</span>
    <span id="now-artist">Rihanna</span>
    <button id="like" aria-label="Save song" aria-pressed="true">
      ${icon('<circle cx="24" cy="24" r="19.5"/><path d="M14 24l7 7 13-14" stroke-width="4.9"/>')}
    </button>
    <button id="add" aria-label="Add to playlist" aria-pressed="false">
      ${icon('<circle cx="24" cy="24" r="19.6"/><path stroke-width="4.5" d="M14.5 24h19M24 15v18"/>')}
    </button>
    <button id="shuffle" aria-label="Shuffle" aria-pressed="false">
      ${icon('<path d="M6 12.6c4.2 0 6.6 2.4 9.7 6.4M6.8 35.5C19 35.5 21.5 13 34.8 13H40M35.5 8l5 5-5 5.3M25 30.2c3 4 6 5.2 10 5.2h5M35.5 29.8l5 5.6-5 4.8"/>')}
    </button>
    <button id="prev" aria-label="Previous track">
      ${icon('<defs><linearGradient id="step-light" x2="0%" y2="100%"><stop stop-color="white"/><stop offset=".4" stop-color="#f9fdff"/><stop offset=".61" stop-color="#dcebf3"/><stop offset="1" stop-color="#e4f5ff"/></linearGradient></defs>' + step)}
    </button>
    <button id="play" aria-label="Pause">
      ${icon('<path class="start-symbol" d="M13 5Q13 2 16 4L45 21.5Q48.5 24 45 26.5L16 44Q13 46 13 43Z"/><g class="stop-symbol"><rect x="8.8" y="6" rx="3" width="9.8" height="36.4"/><rect x="30" y="6" rx="3" width="9.4" height="36.4"/></g>')}
    </button>
    <button id="next" aria-label="Next track">${icon(step)}</button>
    <button id="repeat" aria-label="Repeat" aria-pressed="false">
      ${icon('<path d="M14.8 36.3h-1a7.2 7.2 0 0 1-7.5-7.5V15.5Q6.3 9 13 9h22q7 0 7 7v13q0 7.3-8 7.3H25M29 30.7l-5 5.6 5.5 5.5"/>')}
    </button>
    <span id="elapsed">0:42</span>
    <input type="range" id="seek" min="0" max="236" value="42" step="0.1" aria-label="Seek" style="--fill:16.6%;--initial-offset:-10px">
    <span id="duration">3:56</span>
    <button id="device" aria-label="Connect to a device" aria-pressed="false">
      ${icon('<path d="M11.5 40.6q.5 1 2.7.7l-2.6-2.5M14 33v-2H7q-3 0-3-3V11q0-4 4-4H40q4 0 4 4v27q0 3-3 3H27q-3 0-3-3V27m0 5h11l-.8-7"/><path stroke-width="3.7" d="M12 21v-2h3l-1.6 2" opacity=".9"/><path d="M27 18.4h5" opacity=".3"/>')}
    </button>
    <button id="mute" aria-label="Mute" aria-pressed="false">
      ${icon('<path d="M7 18.5h5L25 8v33L12 31H7q-4 0-4-4v-4q0-4.5 4-4.5Z"/><path class="sound-waves" d="M33.8 14q9 9.8 0 20M40.7 8q13.5 16 0 32"/><path class="no-sound" d="M34.5 18l12 12m0-12-12 12"/>',52)}
    </button>
    <input type="range" id="volume" min="0" max="100" value="74" aria-label="Volume" style="--fill:74%">
    <button id="fullscreen" aria-label="Full screen" aria-pressed="false">
      ${icon('<rect x="5" y="7" rx="5.5" width="38.5" height="34"/><path fill="currentColor" stroke="none" d="M12.5 13.5l14 2.5-4 2.5h-7L13 23ZM32 14h4v9h-6v-5h2ZM13 28h5v6h-5zM32 28h4v6H25a2 2 0 0 1 0-4h7Z"/><path d="M16 21h4" opacity=".2"/>')}
    </button>
  `;
})();

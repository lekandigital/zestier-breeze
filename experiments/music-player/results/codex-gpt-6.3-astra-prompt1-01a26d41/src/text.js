(() => {
  // The first eight rows are local placeholders. Only the tail of the ninth
  // title and the lower edges of the tenth are visible behind the sleeve.
  const tracks = window.TRACKS = [
    ['endless', 155], ['thank you for recording', 125], ['family and friends', 198],
    ['obvious', 173], ['choke enough', 215], ['visa', 157], ['live on air', 124],
    ['take me by the hand', 168], ['plague dogs', 105], ['forces', 64],
    ['harvest sky', 233], ['want to wanna come back', 166], ['blade bird', 198]
  ].map(([title, duration]) => ({title, duration}));

  // Timing is synthetic. A line break here is a break in the printed excerpt.
  const cues = [
    ['I love the city and the', 'friends I got'],
    ['Somedays, I’m sitting', 'on a rock'],
    ['Hm, yeah'],
    ['I want to wanna want', 'to wanna come back'],
    ['I took a walk through', 'my neighborhood', 'street'],
    ['To take a break from', 'my bedroom sleep']
  ];
  const starts = [0, 16, 30, 45, 56.4165, 100, 166];
  const format = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  const mark = (button, active) => {
    if (active) button.setAttribute('aria-current', 'true');
    else button.removeAttribute('aria-current');
  };
  function add(parent, tag, className, value) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (value != null) el.textContent = value;
    parent.append(el);
    return el;
  }
  function digits(node, value) {
    node.replaceChildren();
    // Narrow the alternate one without changing the spacing of round figures.
    for (const c of value) {
      if (c === '1') add(node, 'span', node.firstChild ? 'narrow inner-one' : 'narrow', c);
      else node.append(c);
    }
  }
  function moveListFocus(list, items) {
    list.addEventListener('keydown', e => {
      const n = items.indexOf(e.target);
      if (n < 0) return;
      const next = {ArrowUp:n-1, ArrowDown:n+1, Home:0, End:items.length-1}[e.key];
      if (next === undefined) return;
      e.preventDefault();
      e.stopPropagation();
      items[Math.max(0, Math.min(items.length-1, next))].focus();
    });
  }

  window.createText = (root, callbacks) => {
    const title = add(root, 'h1');
    title.id = 'title';
    title.setAttribute('aria-live', 'polite');
    const metadata = add(root, 'div', 'metadata');
    add(metadata, 'span', 'performer', 'Oklou');
    add(metadata, 'span', 'middot', '•');
    add(metadata, 'span', 'album-name', 'choke enough');
    const elapsed = add(root, 'span', 'clock');
    elapsed.id = 'elapsed';
    const duration = add(root, 'span', 'clock');
    duration.id = 'duration';

    const list = add(root, 'section');
    list.id = 'tracks';
    list.setAttribute('aria-label', 'Tracks');
    const rows = tracks.map(({title, duration}, index) => {
      const button = add(list, 'button', 'track');
      button.type = 'button';
      button.dataset.index = index;
      button.setAttribute('aria-label', 'Play track ' + (index+1) + ', ' + title + ', Oklou, ' + format(duration));
      digits(add(button, 'span', 'track-number'), String(index+1));
      add(button, 'span', 'track-name', title);
      add(button, 'span', 'track-artist', 'Oklou');
      digits(add(button, 'span', 'track-length'), format(duration));
      button.addEventListener('click', () => callbacks.select(index));
      return button;
    });
    moveListFocus(list, rows);
    // The sleeve masks the top-left corner. Keep the focused title clear of it.
    list.addEventListener('focusin', event => {
      const row = event.target;
      if (row.matches('.track:focus-visible') && row.offsetTop - list.scrollTop < 280) {
        list.scrollTop = row.offsetTop - 280;
      }
    });

    const lyrics = add(root, 'section');
    lyrics.id = 'lyrics';
    lyrics.setAttribute('aria-label', 'Lyrics');
    let lastTrack = -1, lastTime = -1, lastCue = -1, length = 166;
    let manual = false, jump = false, idle = 0;
    function follow(animate) {
      const button = cueButtons[lastCue];
      if (!button || lyrics.hidden || manual) return;
      const top = button.offsetTop - Math.round((lyrics.clientHeight - button.offsetHeight)/2);
      lyrics.scrollTo({top, behavior:animate && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'instant'});
    }
    function handScroll() {
      manual = true;
      clearTimeout(idle);
      idle = setTimeout(() => { manual = false; follow(true); }, 3000);
    }
    function resume() {
      manual = false;
      clearTimeout(idle);
    }
    const cueButtons = cues.map((lines, index) => {
      const button = add(lyrics, 'button', 'cue');
      button.type = 'button';
      button.dataset.index = index;
      button.style.setProperty('--lines', lines.length);
      button.setAttribute('aria-label', 'Seek to ' + lines.join(' '));
      const body = add(button, 'span', 'cue-body');
      for (const line of lines) {
        const row = add(body, 'span', 'lyric-line', line);
        row.dataset.text = line;
      }
      button.addEventListener('click', () => {
        resume();
        jump = true;
        callbacks.seek(starts[index] * length / 166);
      });
      return button;
    });
    moveListFocus(lyrics, cueButtons);
    lyrics.addEventListener('wheel', handScroll, {passive:true});
    lyrics.addEventListener('touchmove', handScroll, {passive:true});
    lyrics.addEventListener('focusin', e => {
      if (e.target.matches(':focus-visible')) handScroll();
    });
    lyrics.addEventListener('keydown', e => {
      if (['PageUp','PageDown','ArrowUp','ArrowDown','Home','End'].includes(e.key)) handScroll();
    });
    // The bottom of the panel clips an indistinct line. Reuse the first
    // line of the excerpt for the small blurred lead-in to the next pass.
    const tail = add(lyrics, 'div', 'cue-tail', cues[0][0]);
    tail.setAttribute('aria-hidden','true');
    function reflectAtLip() {
      const gap = lyrics.scrollTop + lyrics.clientHeight - 4 - tail.offsetTop;
      // A reflection belongs to the rim. Dissolve it before the excerpt
      // reaches the open area below the last sung line.
      tail.style.opacity = Math.min(1, Math.max(0, (33 - gap) / 8));
      tail.style.setProperty('--lip', (gap + 23.5) + 'px');
    }
    lyrics.addEventListener('scroll', reflectAtLip, {passive:true});

    function update(state) {
      const changed = state.index !== lastTrack;
      const opening = lyrics.hidden && state.lyrics;
      if (lyrics.hidden === state.lyrics) lyrics.hidden = !state.lyrics;
      if (changed) {
        title.textContent = tracks[state.index].title;
        length = state.duration;
        digits(duration, format(length));
        rows.forEach((row, i) => mark(row, i === state.index));
        const active = rows[state.index];
        if (lastTrack === -1) list.scrollTop = list.scrollHeight;
        else if (active.offsetTop < list.scrollTop + 280 ||
                 active.offsetTop + active.offsetHeight > list.scrollTop + list.clientHeight) {
          list.scrollTop = active.offsetTop - (list.clientHeight - active.offsetHeight)/2;
        }
        lastTrack = state.index;
      }
      if (lastTime !== Math.floor(state.time)) {
        lastTime = Math.floor(state.time);
        digits(elapsed, format(state.time));
      }
      if (!state.lyrics) return;
      const time = state.time * 166 / length;
      let index = 0;
      while (index < cues.length - 1 && time + 1e-6 >= starts[index + 1]) index++;
      if (changed || opening) resume();
      if (changed || opening || jump || index !== lastCue) {
        cueButtons.forEach((button, i) => {
          mark(button, i === index);
          button.dataset.distance = Math.min(3, Math.abs(i-index));
        });
        lastCue = index;
        follow(!changed && !opening && !jump);
        reflectAtLip();
        jump = false;
      }
      const progress = (time - starts[index]) / (starts[index+1] - starts[index]);
      const lines = cueButtons[index].firstElementChild.children;
      // Interpolate by line, with a short feather on the advancing edge.
      // At 54s the feather's midpoint is near x2873 on the second line.
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const p = Math.max(0, Math.min(1, progress * lines.length - i));
        line.style.setProperty('--edge', `calc(${100*p}% + ${86*p-43}px)`);
      }
    }
    return {update};
  };
})();

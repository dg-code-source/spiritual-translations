(function () {
  const root = document.documentElement;
  const THEME_KEY = "st_theme";
  const SIZE_KEY = "st_font_size";
  const LANG_KEY = "st_lang_mode";

  // Theme
  const savedTheme = localStorage.getItem(THEME_KEY) || "light";
  root.setAttribute("data-theme", savedTheme);

  function updateThemeBtns() {
    const cur = root.getAttribute("data-theme");
    document.querySelectorAll("[data-set-theme]").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-set-theme") === cur);
    });
  }
  document.querySelectorAll("[data-set-theme]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const t = btn.getAttribute("data-set-theme");
      root.setAttribute("data-theme", t);
      localStorage.setItem(THEME_KEY, t);
      updateThemeBtns();
    });
  });
  updateThemeBtns();

  // Font size
  let size = parseFloat(localStorage.getItem(SIZE_KEY) || "1.06");
  function applySize() {
    size = Math.min(1.5, Math.max(0.86, size));
    root.style.setProperty("--read-size", size.toFixed(2) + "rem");
    localStorage.setItem(SIZE_KEY, size.toFixed(2));
  }
  applySize();
  document.querySelectorAll("[data-font-delta]").forEach((btn) => {
    btn.addEventListener("click", () => {
      size += parseFloat(btn.getAttribute("data-font-delta"));
      applySize();
    });
  });

  // Reading progress & back-to-top
  const prog = document.querySelector(".progress-bar");
  const backTop = document.querySelector(".back-top");
  function onScroll() {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    if (prog && h > 0) {
      prog.style.width = Math.min(100, Math.max(0, (window.scrollY / h) * 100)) + "%";
    }
    if (backTop) backTop.classList.toggle("visible", window.scrollY > 420);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (backTop) backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

  // Reader language / split toggle
  const panesEl = document.querySelector(".panes");
  const langBtns = document.querySelectorAll("[data-lang-mode]");
  if (panesEl && langBtns.length) {
    const panes = Array.from(panesEl.querySelectorAll(".pane"));
    const available = new Set(panes.map((p) => p.getAttribute("data-pane")));
    const canSplit = available.has("english") && panes.length >= 2;

    function applyMode(mode) {
      let chosen = mode;
      if (chosen === "split" && !canSplit) chosen = panes[0].getAttribute("data-pane");
      if (chosen !== "split" && !available.has(chosen)) {
        chosen = available.has("hindi") ? "hindi" : panes[0].getAttribute("data-pane");
      }
      panesEl.classList.toggle("split", chosen === "split");
      panes.forEach((p) => {
        const key = p.getAttribute("data-pane");
        if (chosen === "split") {
          const secondKey = available.has("hindi")
            ? "hindi"
            : panes.find((x) => x.getAttribute("data-pane") !== "english")?.getAttribute("data-pane");
          p.hidden = !(key === "english" || key === secondKey);
        } else {
          p.hidden = key !== chosen;
        }
      });
      langBtns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-lang-mode") === chosen));
      localStorage.setItem(LANG_KEY, chosen);
    }

    const savedMode = localStorage.getItem(LANG_KEY) || (available.has("hindi") ? "hindi" : panes[0].getAttribute("data-pane"));
    applyMode(savedMode);
    langBtns.forEach((b) => b.addEventListener("click", () => applyMode(b.getAttribute("data-lang-mode"))));

    // Keyboard prev/next
    const prevLink = document.querySelector(".talk-nav a.prev");
    const nextLink = document.querySelector(".talk-nav a.next");
    document.addEventListener("keydown", (e) => {
      if (["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) return;
      if (e.key === "[" && prevLink) window.location.href = prevLink.href;
      if (e.key === "]" && nextLink) window.location.href = nextLink.href;
    });
  }

  // Native HTML5 Audio Player (0.5x–2.0x fine speed, skip ±15s, edition switch, toggleable YouTube)
  const SPEED_KEY = "st_audio_speed";
  const audioCard = document.querySelector(".audio-card");
  if (audioCard) {
    const audioEl = audioCard.querySelector("audio");
    const dlLink = audioCard.querySelector(".audio-dl-link");
    const caption = audioCard.querySelector(".audio-caption");
    const tabs = audioCard.querySelectorAll("[data-audio-url]");
    const slider = audioCard.querySelector(".speed-slider");
    const readout = audioCard.querySelector(".speed-readout");
    const presets = audioCard.querySelectorAll("[data-speed-preset]");

    let speed = parseFloat(localStorage.getItem(SPEED_KEY) || "1.0");
    function applySpeed(val) {
      speed = Math.min(2.0, Math.max(0.5, Math.round(val * 20) / 20));
      if (audioEl) audioEl.playbackRate = speed;
      if (slider) slider.value = speed.toFixed(2);
      if (readout) readout.textContent = speed.toFixed(2) + "×";
      presets.forEach((b) => {
        b.classList.toggle("active", Math.abs(parseFloat(b.dataset.speedPreset) - speed) < 0.01);
      });
      localStorage.setItem(SPEED_KEY, speed.toFixed(2));
    }

    function fmtMB(bytes) {
      const n = parseInt(bytes || "0", 10);
      return n > 0 ? ` (${(n / 1048576).toFixed(1)} MB)` : "";
    }

    function loadTrack(url, title, dur, sizeBytes, autoplay) {
      if (!audioEl) return;
      audioEl.src = url;
      audioEl.playbackRate = speed;
      if (dlLink) {
        dlLink.href = url;
        dlLink.textContent = "↓ Download MP3" + fmtMB(sizeBytes);
      }
      if (caption) caption.textContent = title + (dur ? ` · ${dur}` : "");
      if (autoplay) audioEl.play().catch(() => {});
    }

    if (tabs.length) {
      const t0 = tabs[0];
      loadTrack(t0.dataset.audioUrl, t0.dataset.audioTitle, t0.dataset.audioDur, t0.dataset.audioSize, false);
      tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
          tabs.forEach((t) => t.classList.toggle("active", t === tab));
          loadTrack(tab.dataset.audioUrl, tab.dataset.audioTitle, tab.dataset.audioDur, tab.dataset.audioSize, !audioEl.paused);
        });
      });
    } else if (audioEl && audioEl.dataset.audioUrl) {
      loadTrack(audioEl.dataset.audioUrl, audioEl.dataset.audioTitle, audioEl.dataset.audioDur, audioEl.dataset.audioSize, false);
    }

    applySpeed(speed);
    if (slider) slider.addEventListener("input", () => applySpeed(parseFloat(slider.value)));
    presets.forEach((b) => b.addEventListener("click", () => applySpeed(parseFloat(b.dataset.speedPreset))));
    audioCard.querySelectorAll("[data-skip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!audioEl) return;
        const delta = parseFloat(btn.dataset.skip);
        audioEl.currentTime = Math.max(0, Math.min(audioEl.duration || Infinity, audioEl.currentTime + delta));
      });
    });

    // Pause audio automatically if user switches to YouTube video toggle
    const ytToggle = document.querySelector("[data-toggle-video]");
    const vCard = document.querySelector(".video-card");
    if (ytToggle && vCard) {
      ytToggle.addEventListener("click", () => {
        const willShow = vCard.hidden;
        vCard.hidden = !willShow;
        ytToggle.classList.toggle("active", willShow);
        ytToggle.textContent = willShow ? "Hide YouTube Video" : "▶ Show YouTube Video";
        if (willShow && audioEl && !audioEl.paused) audioEl.pause();
        if (willShow) vCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });
    }
  }

  // YouTube lazy-load player & multi-video switcher
  const videoCard = document.querySelector(".video-card");
  if (videoCard) {
    const wrap = videoCard.querySelector(".video-frame-wrap");
    const extLink = videoCard.querySelector(".video-ext-link");
    const caption = videoCard.querySelector(".video-caption");
    const tabs = videoCard.querySelectorAll("[data-video-id]");

    function renderFacade(vid, title, kind, duration) {
      const isShort = kind === "short";
      wrap.classList.toggle("is-short", isShort);
      wrap.innerHTML = "";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "video-facade";
      btn.setAttribute("aria-label", "Play video: " + title);
      const img = document.createElement("img");
      img.src = `https://i.ytimg.com/vi/${vid}/hqdefault.jpg`;
      img.alt = title;
      img.loading = "lazy";
      const play = document.createElement("span");
      play.className = "play-btn";
      btn.appendChild(img);
      btn.appendChild(play);
      btn.addEventListener("click", () => {
        const iframe = document.createElement("iframe");
        iframe.src = `https://www.youtube-nocookie.com/embed/${vid}?autoplay=1&rel=0`;
        iframe.title = title;
        iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
        iframe.allowFullscreen = true;
        wrap.innerHTML = "";
        wrap.appendChild(iframe);
      });
      wrap.appendChild(btn);
      if (extLink) extLink.href = isShort ? `https://www.youtube.com/shorts/${vid}` : `https://www.youtube.com/watch?v=${vid}`;
      if (caption) caption.textContent = title + (duration ? ` · ${duration}` : "");
    }

    if (tabs.length) {
      const first = tabs[0];
      renderFacade(first.dataset.videoId, first.dataset.videoTitle, first.dataset.videoKind, first.dataset.videoDur);
      tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
          tabs.forEach((t) => t.classList.toggle("active", t === tab));
          renderFacade(tab.dataset.videoId, tab.dataset.videoTitle, tab.dataset.videoKind, tab.dataset.videoDur);
        });
      });
    } else if (wrap && wrap.dataset.videoId) {
      renderFacade(wrap.dataset.videoId, wrap.dataset.videoTitle, wrap.dataset.videoKind, wrap.dataset.videoDur);
    }
  }

  // Index search & filter
  const searchInput = document.getElementById("search-input");
  const filterBtns = document.querySelectorAll("[data-filter-coll]");
  const statusBtns = document.querySelectorAll("[data-filter-status]");
  const videoBtns = document.querySelectorAll("[data-filter-video]");
  const resultMeta = document.getElementById("result-meta");
  const emptyState = document.getElementById("empty-state");

  if (searchInput) {
    let activeColl = "all";
    let activeStatus = "all";
    let activeVideo = "all";

    function applyFilter() {
      const q = searchInput.value.trim().toLowerCase();
      let visibleTalks = 0;
      document.querySelectorAll(".coll-section").forEach((sec) => {
        const sc = sec.getAttribute("data-coll");
        let secVisible = 0;
        sec.querySelectorAll(".book-group").forEach((bg) => {
          let bgVisible = 0;
          bg.querySelectorAll(".talk-card").forEach((card) => {
            const haystack = card.getAttribute("data-search") || "";
            const st = card.getAttribute("data-status") || "";
            const hv = card.getAttribute("data-has-video") || "0";
            const matchColl = activeColl === "all" || sc === activeColl;
            const matchStatus = activeStatus === "all" || st.includes(activeStatus);
            const matchVideo = activeVideo === "all" || (activeVideo === "yes" && hv === "1");
            const matchQ = !q || haystack.includes(q);
            const show = matchColl && matchStatus && matchVideo && matchQ;
            card.style.display = show ? "" : "none";
            if (show) {
              bgVisible++;
              secVisible++;
              visibleTalks++;
            }
          });
          bg.style.display = bgVisible ? "" : "none";
        });
        sec.style.display = secVisible ? "" : "none";
      });
      if (resultMeta) resultMeta.textContent = `Showing ${visibleTalks} teaching${visibleTalks === 1 ? "" : "s"}`;
      if (emptyState) emptyState.style.display = visibleTalks === 0 ? "block" : "none";
    }

    searchInput.addEventListener("input", applyFilter);
    filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const v = btn.getAttribute("data-filter-coll");
        activeColl = activeColl === v && v !== "all" ? "all" : v;
        document.querySelectorAll("[data-filter-coll]").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-filter-coll") === activeColl);
        });
        applyFilter();
        if (activeColl !== "all") {
          const target = document.getElementById("coll-" + activeColl);
          if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
    });
    statusBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeStatus = btn.getAttribute("data-filter-status");
        statusBtns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-filter-status") === activeStatus));
        applyFilter();
      });
    });
    videoBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const v = btn.getAttribute("data-filter-video");
        activeVideo = activeVideo === v ? "all" : v;
        videoBtns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-filter-video") === activeVideo));
        applyFilter();
      });
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement !== searchInput) {
        e.preventDefault();
        searchInput.focus();
      }
    });
    applyFilter();
  }
})();

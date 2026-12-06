(() => {
  "use strict";

  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const i18n = window.SITE_I18N || { locales: [] };
  const LOCALES = i18n.locales || [];
  const STORAGE_KEY = "pch.lang";

  const defaults = {
    text: new Map(),
    aria: new Map(),
    placeholder: new Map(),
    title: new Map(),
    docTitle: document.title,
    description: ($('meta[name="description"]') || {}).content || ""
  };

  $$("[data-i18n]").forEach((el) => defaults.text.set(el, el.textContent));
  $$("[data-i18n-aria]").forEach((el) => defaults.aria.set(el, el.getAttribute("aria-label") || ""));
  $$("[data-i18n-placeholder]").forEach((el) => defaults.placeholder.set(el, el.getAttribute("placeholder") || ""));
  $$("[data-i18n-title]").forEach((el) => defaults.title.set(el, el.getAttribute("title") || ""));

  const normalize = (code) => {
    const value = String(code || "").toLowerCase();
    if (value.startsWith("pt")) return "pt-BR";
    if (value.startsWith("de")) return "de";
    if (value.startsWith("es")) return "es";
    return "en";
  };

  const readStored = () => {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch {
      return null;
    }
  };

  const store = (code) => {
    try {
      localStorage.setItem(STORAGE_KEY, code);
    } catch {
      /* storage disabled */
    }
  };

  const fromUrl = () => new URLSearchParams(window.location.search).get("lang");

  const detectLang = () => {
    const urlLang = fromUrl();
    if (urlLang) return normalize(urlLang);
    const stored = readStored();
    if (stored) return normalize(stored);
    for (const candidate of navigator.languages || [navigator.language || "en"]) {
      const normalized = normalize(candidate);
      if (normalized !== "en") return normalized;
    }
    return "en";
  };

  const t = (key, code) => {
    const dict = i18n[code] || {};
    return dict[key];
  };

  let activeLang = "en";

  const applyLang = (code, options = {}) => {
    const lang = normalize(code);
    const dict = i18n[lang] || {};
    activeLang = lang;

    document.documentElement.lang = lang === "pt-BR" ? "pt-BR" : lang;

    $$("[data-i18n]").forEach((el) => {
      const key = el.dataset.i18n;
      el.textContent = dict[key] ?? defaults.text.get(el) ?? "";
    });
    $$("[data-i18n-aria]").forEach((el) => {
      const key = el.dataset.i18nAria;
      el.setAttribute("aria-label", dict[key] ?? defaults.aria.get(el) ?? "");
    });
    $$("[data-i18n-placeholder]").forEach((el) => {
      const key = el.dataset.i18nPlaceholder;
      el.setAttribute("placeholder", dict[key] ?? defaults.placeholder.get(el) ?? "");
    });
    $$("[data-i18n-title]").forEach((el) => {
      const key = el.dataset.i18nTitle;
      el.setAttribute("title", dict[key] ?? defaults.title.get(el) ?? "");
    });

    document.title = dict["meta.title"] ?? defaults.docTitle;
    const meta = $('meta[name="description"]');
    if (meta) meta.content = dict["meta.description"] ?? defaults.description;

    $$("[data-lang]").forEach((button) => {
      button.setAttribute("aria-pressed", String(normalize(button.dataset.lang) === lang));
    });

    store(lang);
    window.__siteLang = lang;
    document.dispatchEvent(new CustomEvent("site:langchange", { detail: { lang } }));

    if (options.animate && !reduceMotion) {
      const flash = document.createElement("div");
      flash.className = "lang-flash";
      document.body.appendChild(flash);
      window.setTimeout(() => flash.remove(), 520);
    }
  };

  applyLang(detectLang());

  $$("[data-lang]").forEach((button) => {
    button.addEventListener("click", () => applyLang(button.dataset.lang, { animate: true }));
  });

  /* Boot sequence: a short terminal power-on, once per session. */
  const boot = $("#boot");
  let bootPending = false;
  if (boot) {
    let seen = false;
    try {
      seen = sessionStorage.getItem("pch.booted") === "1";
    } catch {
      seen = true;
    }
    if (seen || reduceMotion) {
      boot.remove();
    } else {
      bootPending = true;
      document.documentElement.classList.add("is-booting");
      window.setTimeout(() => {
        boot.classList.add("is-done");
        try {
          sessionStorage.setItem("pch.booted", "1");
        } catch {
          /* ignore */
        }
        window.setTimeout(() => {
          boot.remove();
          document.documentElement.classList.remove("is-booting");
          startHero();
        }, 460);
      }, 1050);
    }
  }

  /* Decrypt-style headline reveal. */
  const GLYPHS = "!<>-_\\/[]{}—=+*^?#$%&0123456789ABCDEF";

  const decrypt = (el) => {
    if (!el || reduceMotion) return;
    const original = el.dataset.text || el.textContent;
    el.dataset.text = original;
    const duration = 620;
    const start = performance.now();
    let frame = 0;

    const tick = (now) => {
      const progress = Math.min(1, (now - start) / duration);
      const resolved = Math.floor(original.length * progress);
      let output = "";
      for (let i = 0; i < original.length; i += 1) {
        const char = original[i];
        if (char === " " || i < resolved) {
          output += char;
        } else {
          output += GLYPHS[Math.floor(Math.random() * GLYPHS.length)];
        }
      }
      el.textContent = output;
      if (progress < 1) {
        frame = requestAnimationFrame(tick);
      } else {
        el.textContent = original;
        el.classList.add("is-glitching");
        window.setTimeout(() => el.classList.remove("is-glitching"), 900);
      }
    };
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(tick);
  };

  const syncDecryptText = () => {
    $$("[data-decrypt]").forEach((el) => {
      const current = el.textContent.trim();
      if (current) el.dataset.text = current;
    });
  };

  const syncHeroLabel = () => {
    const title = $("#hero-title");
    if (!title) return;
    const parts = ["hero.title1", "hero.title2", "hero.title3"]
      .map((key) => title.querySelector(`[data-i18n="${key}"]`)?.textContent.trim())
      .filter(Boolean);
    if (parts.length === 3) title.setAttribute("aria-label", parts.join(" "));
  };

  const startHero = () => {
    syncDecryptText();
    syncHeroLabel();
    $$("[data-decrypt]").forEach((el, index) => {
      if (reduceMotion) return;
      window.setTimeout(() => decrypt(el), index * 130);
    });
    typeCommand();
  };

  document.addEventListener("site:langchange", () => {
    syncDecryptText();
    syncHeroLabel();
    if (reduceMotion) return;
    $$("[data-decrypt]").forEach((el, index) => {
      window.setTimeout(() => decrypt(el), index * 60);
    });
  });

  /* Terminal command typing. */
  const typeCommand = () => {
    const el = $("#typedCmd");
    if (!el) return;
    const text = el.dataset.typed || el.textContent;
    if (reduceMotion) {
      el.textContent = text;
      revealTerminal();
      return;
    }
    el.textContent = "";
    let index = 0;
    const step = () => {
      el.textContent = text.slice(0, index);
      index += 1;
      if (index <= text.length) {
        window.setTimeout(step, 26 + Math.random() * 34);
      } else {
        revealTerminal();
      }
    };
    window.setTimeout(step, 220);
  };

  const revealTerminal = () => {
    $$("[data-term-line]").forEach((line, index) => {
      window.setTimeout(() => line.classList.add("is-in"), 140 * index);
    });
  };

  if (!bootPending) startHero();

  /* Scroll reveals. */
  const revealItems = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    revealItems.forEach((el, index) => {
      el.classList.add("reveal");
      if (el.dataset.delay) el.style.transitionDelay = `${el.dataset.delay}ms`;
      observer.observe(el);
    });
  } else {
    revealItems.forEach((el) => el.classList.add("is-visible"));
  }

  /* Active nav link. */
  const navLinks = $$("[data-nav]");
  const sections = navLinks
    .map((link) => {
      const id = link.getAttribute("href");
      return id && id.startsWith("#") ? document.getElementById(id.slice(1)) : null;
    })
    .filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    const navObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          navLinks.forEach((link) => {
            const match = link.getAttribute("href") === `#${entry.target.id}`;
            if (match) link.setAttribute("aria-current", "true");
            else link.removeAttribute("aria-current");
          });
        });
      },
      { rootMargin: "-20% 0px -65% 0px", threshold: 0 }
    );
    sections.forEach((section) => navObserver.observe(section));
  }

  /* Mobile menu. */
  const menuBtn = $("#menuBtn");
  const menu = $("#mobileMenu");
  if (menuBtn && menu) {
    const setOpen = (open) => {
      menu.classList.toggle("is-open", open);
      menuBtn.setAttribute("aria-expanded", String(open));
      menu.inert = !open;
    };
    menu.inert = true;
    menuBtn.addEventListener("click", () => setOpen(!menu.classList.contains("is-open")));
    $$("a", menu).forEach((link) => link.addEventListener("click", () => setOpen(false)));
    window.addEventListener("resize", () => {
      if (window.innerWidth >= 768) setOpen(false);
    });
  }

  /* Docker / native config tabs. */
  const tabNative = $("#tabNative");
  const tabDocker = $("#tabDocker");
  const paneNative = $("#paneNative");
  const paneDocker = $("#paneDocker");
  if (tabNative && tabDocker && paneNative && paneDocker) {
    const setTab = (mode) => {
      const isDocker = mode === "docker";
      tabNative.setAttribute("aria-selected", String(!isDocker));
      tabDocker.setAttribute("aria-selected", String(isDocker));
      tabNative.classList.toggle("bg-phosphor/10", !isDocker);
      tabNative.classList.toggle("text-phosphor", !isDocker);
      tabNative.classList.toggle("text-fog-faint", isDocker);
      tabDocker.classList.toggle("bg-phosphor/10", isDocker);
      tabDocker.classList.toggle("text-phosphor", isDocker);
      tabDocker.classList.toggle("text-fog-faint", !isDocker);
      paneNative.classList.toggle("hidden", isDocker);
      paneDocker.classList.toggle("hidden", !isDocker);
    };
    tabNative.addEventListener("click", () => setTab("native"));
    tabDocker.addEventListener("click", () => setTab("docker"));
    tabNative.addEventListener("keydown", (event) => {
      if (event.key === "ArrowRight") {
        event.preventDefault();
        setTab("docker");
        tabDocker.focus();
      }
    });
    tabDocker.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        setTab("native");
        tabNative.focus();
      }
    });
  }

  /* Copy buttons with graceful fallback. */
  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
  };

  $$("[data-copy]").forEach((button) => {
    button.addEventListener("click", async () => {
      const target = button.dataset.copy;
      const text = button.dataset.copyText || (target ? (document.querySelector(target)?.innerText || "") : "");
      if (!text) return;
      const label = $("[data-copy-label]", button);
      const previous = label ? label.textContent : button.textContent;
      try {
        await copyText(text);
        button.classList.add("is-copied");
        if (label) label.textContent = "COPIED";
        else button.textContent = "COPIED";
      } catch {
        if (label) label.textContent = "ERROR";
        else button.textContent = "ERROR";
      }
      window.setTimeout(() => {
        button.classList.remove("is-copied");
        if (label) label.textContent = previous;
        else button.textContent = previous;
      }, 1600);
    });
  });

  /* Hook catalog: category filter + text search. */
  const cards = $$("[data-hook]");
  const chips = $$("[data-filter]");
  const search = $("#hookSearch");
  const empty = $("#hooksEmpty");
  let activeFilter = "all";

  const applyCatalog = () => {
    const query = (search?.value || "").trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const tags = (card.dataset.tags || "").split(/\s+/);
      const haystack = (card.dataset.search || "").toLowerCase();
      const matchesFilter = activeFilter === "all" || tags.includes(activeFilter);
      const matchesQuery = !query || haystack.includes(query);
      const show = matchesFilter && matchesQuery;
      card.hidden = !show;
      if (show) visible += 1;
    });
    if (empty) empty.hidden = visible > 0;
  };

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      activeFilter = chip.dataset.filter;
      chips.forEach((item) => item.setAttribute("aria-pressed", String(item === chip)));
      applyCatalog();
    });
  });

  if (search) {
    search.addEventListener("input", applyCatalog);
    search.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        search.value = "";
        applyCatalog();
        search.blur();
      }
    });
  }

  /* Bruteforce console animation. */
  const bf = $("#bruteforce");
  if (bf) {
    const counter = $("#bfCounter");
    const candidate = $("#bfCandidate");
    const percent = $("#bfPercent");
    const bar = $("#bfBar");
    const granted = $("#bfGranted");
    const pool = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789!@#$%&*_-";
    let attempts = 8472130;
    let running = false;
    let timer = 0;

    const paintCandidate = () => {
      if (!candidate) return;
      const template = candidate.dataset.template || "AKIA_9x#K_mP2!_qL8z";
      let out = "";
      for (let i = 0; i < template.length; i += 1) {
        const char = template[i];
        if (char === " " || Math.random() > 0.55) out += char;
        else out += pool[Math.floor(Math.random() * pool.length)];
      }
      candidate.textContent = out;
    };

    const tick = () => {
      attempts += 900 + Math.floor(Math.random() * 8200);
      if (counter) counter.textContent = String(attempts).padStart(8, "0");
      paintCandidate();
    };

    const start = () => {
      if (running) return;
      running = true;
      if (reduceMotion) {
        if (counter) counter.textContent = "00847213";
        if (percent) percent.textContent = "68%";
        if (bar) bar.style.width = "68%";
        granted?.classList.add("is-visible");
        return;
      }
      tick();
      timer = window.setInterval(tick, 92);
      window.setTimeout(() => {
        if (percent) percent.textContent = "68%";
        if (bar) bar.style.width = "68%";
      }, 260);
      window.setTimeout(() => granted?.classList.add("is-visible"), 1700);
      $$("[data-bf-log]").forEach((line, index) => {
        window.setTimeout(() => line.classList.add("is-in"), 300 + index * 260);
      });
    };

    const stop = () => {
      running = false;
      clearInterval(timer);
    };

    if ("IntersectionObserver" in window) {
      const obs = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => (entry.isIntersecting ? start() : stop()));
        },
        { threshold: 0.15 }
      );
      obs.observe(bf);
    } else {
      start();
    }
  }

  /* Matrix rain behind the bruteforce panel. */
  const canvas = $("#matrix");
  if (canvas && !reduceMotion) {
    const ctx = canvas.getContext("2d");
    const chars = "01ABCDEF<>[]{}/\\|!@#$%&*+-=アカサタナハマヤラワ".split("");
    const fontSize = 13;
    let columns = 0;
    let drops = [];
    let frameId = 0;
    let visible = false;
    let last = 0;

    const resize = () => {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.floor(rect.width * dpr));
      canvas.height = Math.max(1, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      columns = Math.max(1, Math.floor(rect.width / fontSize));
      drops = Array.from({ length: columns }, () => Math.random() * (rect.height / fontSize));
    };

    const draw = (now) => {
      if (!visible) return;
      if (now - last > 70) {
        last = now;
        const height = canvas.height / Math.min(window.devicePixelRatio || 1, 2);
        ctx.fillStyle = "rgba(7, 9, 12, 0.08)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.font = `${fontSize}px "JetBrains Mono", monospace`;
        for (let i = 0; i < drops.length; i += 1) {
          const char = chars[Math.floor(Math.random() * chars.length)];
          const x = i * fontSize;
          const y = drops[i] * fontSize;
          ctx.fillStyle = Math.random() > 0.92 ? "rgba(93, 230, 255, 0.65)" : "rgba(0, 255, 156, 0.5)";
          ctx.fillText(char, x, y);
          if (y > height && Math.random() > 0.975) drops[i] = 0;
          drops[i] += 1;
        }
      }
      frameId = requestAnimationFrame(draw);
    };

    const bootMatrix = () => {
      resize();
      if ("IntersectionObserver" in window) {
        const obs = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            visible = entry.isIntersecting;
            if (visible && !frameId) frameId = requestAnimationFrame(draw);
            if (!visible) {
              cancelAnimationFrame(frameId);
              frameId = 0;
            }
          });
        });
        obs.observe(canvas.parentElement);
      } else {
        visible = true;
        frameId = requestAnimationFrame(draw);
      }
      window.addEventListener("resize", resize);
    };

    bootMatrix();
  }

  /* Glitch punctuation on hover/focus of the main title. */
  $$("[data-glitch-hover]").forEach((el) => {
    const trigger = () => {
      if (reduceMotion) return;
      el.classList.remove("is-glitching");
      void el.offsetWidth;
      el.classList.add("is-glitching");
      window.setTimeout(() => el.classList.remove("is-glitching"), 1000);
    };
    el.addEventListener("mouseenter", trigger);
    el.addEventListener("focus", trigger);
  });

  /* Smooth in-page anchor handling that keeps focus and history sane. */
  $$('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (event) => {
      const id = link.getAttribute("href");
      if (!id || id === "#") return;
      const target = document.querySelector(id);
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
      history.replaceState(null, "", id);
      target.setAttribute("tabindex", "-1");
      target.focus({ preventScroll: true });
    });
  });
})();

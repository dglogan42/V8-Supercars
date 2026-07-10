/* V8 Supercars · DAZZA front-end */
(() => {
  const state = {
    eventId: "townsville-500-2026",
    events: [],
    since: 0,
    running: false,
    pollTimer: null,
    lastBurst: null,
    audio: null,
  };

  const $ = (id) => document.getElementById(id);

  async function api(path, opts) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    if (!res.ok) throw new Error(`${path} ${res.status}`);
    const ct = res.headers.get("content-type") || "";
    if (ct.includes("application/json")) return res.json();
    return res;
  }

  function setLive(on) {
    state.running = on;
    const pill = $("live-pill");
    pill.textContent = on ? "● LIVE" : "OFF AIR";
    pill.classList.toggle("on", on);
    $("btn-start").disabled = on;
    $("btn-stop").disabled = !on;
  }

  function renderEvents() {
    const sel = $("event-select");
    sel.innerHTML = state.events
      .map(
        (e) =>
          `<option value="${e.id}" ${e.id === state.eventId ? "selected" : ""}>${e.name} (R${e.round})</option>`
      )
      .join("");
    renderCalendar();
    updateHero();
  }

  function updateHero() {
    const e = state.events.find((x) => x.id === state.eventId);
    if (!e) return;
    $("hero-title").textContent = e.name;
    $("hero-kicker").textContent = `Round ${e.round} · ${e.status.toUpperCase()}`;
    $("hero-sub").textContent = `${e.venue} · ${e.dates}`;
    if (e.image) $("hero-img").src = e.image;
    const sess = $("session-select");
    if (e.sessions?.length) {
      sess.innerHTML = e.sessions
        .map(
          (s, i) =>
            `<option ${s.toLowerCase().includes("race") && i === e.sessions.length - 2 ? "selected" : ""}>${s}</option>`
        )
        .join("");
    }
  }

  function renderCalendar() {
    const grid = $("calendar-grid");
    grid.innerHTML = state.events
      .map(
        (e) => `
      <article class="cal-card ${e.id === state.eventId ? "active" : ""}" data-id="${e.id}">
        <img src="${e.image || "assets/featured_cards_warm_up_lap_9.jpg"}" alt="" />
        <div>
          <h3>${e.name}</h3>
          <p>${e.venue}</p>
          <p>${e.dates}</p>
          <span class="status ${e.status}">${e.status}</span>
        </div>
      </article>`
      )
      .join("");
    grid.querySelectorAll(".cal-card").forEach((card) => {
      card.addEventListener("click", () => {
        state.eventId = card.dataset.id;
        $("event-select").value = state.eventId;
        updateHero();
        renderCalendar();
      });
    });
  }

  function renderStandings(rows) {
    $("standings-body").innerHTML = rows
      .map(
        (r) => `
      <tr>
        <td>${r.pos}</td>
        <td>${r.number}</td>
        <td>${r.name}</td>
        <td>${r.team}</td>
        <td>${r.points}</td>
      </tr>`
      )
      .join("");
  }

  function renderBroadcast(data) {
    const tv = $("tv-links");
    tv.innerHTML = (data.tv || [])
      .map(
        (l) =>
          `<a href="${l.url}" target="_blank" rel="noopener">${l.name}<span>${l.note || ""}</span></a>`
      )
      .join("");
    const rb = $("rebroadcast-links");
    rb.innerHTML = (data.rebroadcast || [])
      .map(
        (l) =>
          `<a href="${l.url}" target="_blank" rel="noopener">${l.name}<span>${l.note || ""}</span></a>`
      )
      .join("");
  }

  function appendLines(lines) {
    const feed = $("commentary-feed");
    for (const line of lines) {
      state.since = Math.max(state.since, line.timestamp || 0);
      const row = document.createElement("article");
      row.className = "line";
      row.innerHTML = `
        <div class="who">DAZZA</div>
        <div>
          <p class="text"></p>
          <p class="meta"></p>
        </div>
        <div class="clip-slot"></div>`;
      row.querySelector(".text").textContent = line.text;
      const bits = [line.event_type, line.score, line.lap ? `Lap ${line.lap}` : ""]
        .filter(Boolean)
        .join(" · ");
      row.querySelector(".meta").textContent = bits;
      const slot = row.querySelector(".clip-slot");
      if (typeof ClipStudio !== "undefined") {
        ClipStudio.attachButton(
          slot,
          dazzaClipLine(line.text, line.event_type || "call")
        );
      }
      feed.appendChild(row);
      if ($("tts-enabled").checked) speak(line.text);
      if (line.score) $("score-chip").textContent = line.score;
    }
    if ($("auto-scroll").checked) {
      feed.scrollTop = feed.scrollHeight;
    }
  }

  async function speak(text) {
    if ($("tts-server").checked) {
      try {
        const url = `/api/tts?commentator=dazza&text=${encodeURIComponent(text)}`;
        const res = await fetch(url);
        if (res.ok) {
          const blob = await res.blob();
          const src = URL.createObjectURL(blob);
          if (state.audio) {
            state.audio.pause();
            URL.revokeObjectURL(state.audio.src);
          }
          state.audio = new Audio(src);
          await state.audio.play().catch(() => {});
          return;
        }
      } catch (_) {}
    }
    if (!window.speechSynthesis) return;
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-AU";
    u.rate = 1.08;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  }

  async function poll() {
    try {
      const data = await api(
        `/api/commentary?event_id=${encodeURIComponent(state.eventId)}&since=${state.since}`
      );
      if (data.lines?.length) appendLines(data.lines);
      setLive(!!data.running);
      if (!data.running && state.pollTimer) {
        /* keep polling lightly while idle for other tabs */
      }
    } catch (err) {
      console.warn(err);
    }
  }

  function startPolling() {
    if (state.pollTimer) clearInterval(state.pollTimer);
    state.pollTimer = setInterval(poll, 1500);
    poll();
  }

  async function start() {
    state.since = 0;
    $("commentary-feed").innerHTML = "";
    await api("/api/start", {
      method: "POST",
      body: JSON.stringify({
        event_id: state.eventId,
        session: $("session-select").value,
      }),
    });
    setLive(true);
    startPolling();
  }

  async function stop() {
    await api("/api/stop", {
      method: "POST",
      body: JSON.stringify({ event_id: state.eventId }),
    });
    setLive(false);
  }

  async function reset() {
    await api("/api/reset", {
      method: "POST",
      body: JSON.stringify({ event_id: state.eventId }),
    });
    state.since = 0;
    $("commentary-feed").innerHTML = "";
    $("score-chip").textContent = "—";
    setLive(false);
  }

  const BURSTS = [
    "Lights out and AWAY WE GO — listen to that V8 choir, mate!",
    "Yeah nah, that was proper racing. Nah yeah — filthy!",
    "You little ripper! Absolute weapon!",
    "Safety car — soft drink and a cry. Reset the brain, boys.",
    "Send it or go home crying into your thongs!",
    "Door handle to door handle — someone's paying at the smashie!",
  ];

  function showBurst() {
    const text = BURSTS[Math.floor(Math.random() * BURSTS.length)];
    state.lastBurst = text;
    $("burst-text").textContent = text;
    $("burst-overlay").hidden = false;
    if ($("tts-enabled").checked) speak(text);
  }

  async function init() {
    const [eventsData, standingsData, broadcastData] = await Promise.all([
      api("/api/events"),
      api("/api/standings"),
      api("/api/broadcast"),
    ]);
    state.events = eventsData.events || [];
    const live = state.events.find((e) => e.status === "live");
    if (live) state.eventId = live.id;
    renderEvents();
    renderStandings(standingsData.drivers || []);
    renderBroadcast(broadcastData);
    startPolling();

    $("event-select").addEventListener("change", (e) => {
      state.eventId = e.target.value;
      updateHero();
      renderCalendar();
      reset();
    });
    $("btn-start").addEventListener("click", start);
    $("btn-stop").addEventListener("click", stop);
    $("btn-reset").addEventListener("click", reset);
    $("btn-dazza-burst").addEventListener("click", showBurst);
    $("burst-close").addEventListener("click", () => {
      $("burst-overlay").hidden = true;
    });
    $("burst-clip").addEventListener("click", () => {
      if (state.lastBurst && typeof ClipStudio !== "undefined") {
        ClipStudio.open(dazzaClipLine(state.lastBurst, "burst"));
      }
    });
    $("btn-tts-test").addEventListener("click", () => {
      speak(
        "G'day legends — Dazza McCrackin here for the Supercars. Let's get amongst it!"
      );
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    init().catch((err) => console.error(err));
  });
})();

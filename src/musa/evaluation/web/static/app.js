/**
 * MUSA Double-Blind Listening Evaluation Client Application
 */

const state = {
  sessionId: null,
  evaluatorId: null,
  trials: [],
  currentIndex: 0,
  answers: {}, // Keyed by query_id: { ratings: { c1: {...}, c2: {...}, c3: {...} }, preferred_candidate: "c1", comment: "" }
  audioPlayers: {}, // Keyed by candidate_id: { audio: HTMLAudioElement, isPlaying: false, isSolo: false, isLooping: true }
};

document.addEventListener("DOMContentLoaded", () => {
  initApp();
});

function initApp() {
  const startBtn = document.getElementById("btn-start-session");
  const evaluatorInput = document.getElementById("evaluator-name-input");

  startBtn.addEventListener("click", () => {
    const name = evaluatorInput.value.trim() || "anonymous";
    startSession(name);
  });

  evaluatorInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      startBtn.click();
    }
  });

  document.getElementById("btn-prev").addEventListener("click", () => {
    if (state.currentIndex > 0) {
      pauseAllAudio();
      state.currentIndex--;
      renderCurrentTrial();
    }
  });

  document.getElementById("btn-next").addEventListener("click", () => {
    if (validateCurrentTrial()) {
      pauseAllAudio();
      if (state.currentIndex < state.trials.length - 1) {
        state.currentIndex++;
        renderCurrentTrial();
      } else {
        submitSession();
      }
    }
  });
}

async function startSession(evaluatorId) {
  try {
    const res = await fetch(`/api/session?evaluator_id=${encodeURIComponent(evaluatorId)}`);
    if (!res.ok) throw new Error("Failed to initialize session");
    const data = await res.json();

    state.sessionId = data.session_id;
    state.evaluatorId = data.evaluator_id;
    state.trials = data.trials;
    state.currentIndex = 0;
    state.answers = {};

    document.getElementById("evaluator-modal").style.display = "none";
    document.getElementById("display-evaluator").textContent = state.evaluatorId;
    document.getElementById("display-session-id").textContent = state.sessionId.slice(0, 8);

    renderCurrentTrial();
  } catch (err) {
    alert("Could not load listening test session: " + err.message);
  }
}

function pauseAllAudio() {
  Object.values(state.audioPlayers).forEach((player) => {
    if (player.audio) {
      player.audio.pause();
      player.isPlaying = false;
      if (player.playBtn) player.playBtn.textContent = "▶";
    }
  });
}

function renderCurrentTrial() {
  const trial = state.trials[state.currentIndex];
  if (!trial) return;

  // Initialize trial answers if not present
  if (!state.answers[trial.query_id]) {
    state.answers[trial.query_id] = {
      ratings: {},
      preferred_candidate: null,
      comment: "",
    };
    trial.candidates.forEach((c) => {
      state.answers[trial.query_id].ratings[c.candidate_id] = {
        semantic_match: null,
        musical_fit: null,
        production_usability: null,
      };
    });
  }

  // Update progress
  const total = state.trials.length;
  const currentNum = state.currentIndex + 1;
  document.getElementById("trial-progress-text").textContent = `Trial ${currentNum} of ${total}`;
  const pct = Math.round((currentNum / total) * 100);
  document.getElementById("progress-bar-fill").style.width = `${pct}%`;

  // Update next button label
  const nextBtn = document.getElementById("btn-next");
  if (state.currentIndex === total - 1) {
    nextBtn.textContent = "Submit Session ✓";
    nextBtn.className = "btn btn-success";
  } else {
    nextBtn.textContent = "Next Trial →";
    nextBtn.className = "btn btn-primary";
  }
  document.getElementById("btn-prev").disabled = state.currentIndex === 0;

  // Query details
  document.getElementById("query-category").textContent = trial.category || "General";
  document.getElementById("query-prompt").textContent = `“${trial.prompt}”`;

  // Constraints
  const constraintsRow = document.getElementById("constraints-row");
  constraintsRow.innerHTML = "";
  if (trial.constraints) {
    for (const [k, v] of Object.entries(trial.constraints)) {
      const pill = document.createElement("div");
      pill.className = "constraint-pill";
      let displayVal = JSON.stringify(v);
      if (typeof v === "object" && v !== null && v.target !== undefined) {
        displayVal = `${v.target} BPM (±${(v.tolerance || 0.04) * 100}%)`;
      } else if (typeof v === "string" || typeof v === "number") {
        displayVal = String(v);
      }
      pill.innerHTML = `<strong>${k.toUpperCase()}:</strong> ${displayVal}`;
      constraintsRow.appendChild(pill);
    }
  }

  // Candidates Grid
  const grid = document.getElementById("candidates-grid");
  grid.innerHTML = "";
  state.audioPlayers = {};

  const currentAns = state.answers[trial.query_id];

  trial.candidates.forEach((c) => {
    const card = createCandidateCard(c, trial.query_id, currentAns);
    grid.appendChild(card);
  });

  // Forced choice preference
  renderPreferenceSection(trial, currentAns);

  window.scrollTo({ top: 0, behavior: "smooth" });
}

function createCandidateCard(candidate, queryId, currentAns) {
  const card = document.createElement("div");
  card.className = "candidate-card";
  card.id = `card-${candidate.candidate_id}`;

  if (currentAns.preferred_candidate === candidate.candidate_id) {
    card.classList.add("preferred");
  }

  const cid = candidate.candidate_id;

  card.innerHTML = `
    <div class="candidate-header">
      <h3 class="candidate-title">${candidate.label}</h3>
    </div>
    <div class="audio-player-box">
      <div class="player-controls">
        <button class="btn-play" id="play-${cid}" title="Play/Pause">▶</button>
        <button class="btn-solo" id="solo-${cid}" title="Solo Candidate">SOLO</button>
        <button class="btn-loop active" id="loop-${cid}" title="Toggle Loop">LOOP</button>
        <div class="time-scrub">
          <input type="range" id="scrub-${cid}" min="0" max="100" value="0" step="0.1">
          <span class="time-display" id="time-${cid}">0:00 / 0:00</span>
        </div>
      </div>
      <div class="volume-row">
        <span>Vol</span>
        <input type="range" id="vol-${cid}" min="0" max="1" step="0.05" value="0.9">
      </div>
    </div>
    <div class="ratings-section">
      <div class="rating-group">
        <div class="rating-label">
          <span>Semantic Match</span>
          <small>1 (Unrelated) → 5 (Matches Prompt)</small>
        </div>
        <div class="scale-buttons" data-criteria="semantic_match">
          ${[1, 2, 3, 4, 5]
            .map(
              (val) => `
            <button class="scale-btn ${
              currentAns.ratings[cid].semantic_match === val ? "selected" : ""
            }" data-val="${val}">${val}</button>
          `
            )
            .join("")}
        </div>
      </div>
      <div class="rating-group">
        <div class="rating-label">
          <span>Musical Fit</span>
          <small>1 (Clashes) → 5 (Flawless Tempo/Key)</small>
        </div>
        <div class="scale-buttons" data-criteria="musical_fit">
          ${[1, 2, 3, 4, 5]
            .map(
              (val) => `
            <button class="scale-btn ${
              currentAns.ratings[cid].musical_fit === val ? "selected" : ""
            }" data-val="${val}">${val}</button>
          `
            )
            .join("")}
        </div>
      </div>
      <div class="rating-group">
        <div class="rating-label">
          <span>Production Usability</span>
          <small>1 (Unusable) → 5 (Mix Ready)</small>
        </div>
        <div class="scale-buttons" data-criteria="production_usability">
          ${[1, 2, 3, 4, 5]
            .map(
              (val) => `
            <button class="scale-btn ${
              currentAns.ratings[cid].production_usability === val ? "selected" : ""
            }" data-val="${val}">${val}</button>
          `
            )
            .join("")}
        </div>
      </div>
    </div>
  `;

  // Attach audio setup
  const audio = new Audio(candidate.audio_url);
  audio.loop = true;
  audio.preload = "auto";

  const playBtn = card.querySelector(`#play-${cid}`);
  const soloBtn = card.querySelector(`#solo-${cid}`);
  const loopBtn = card.querySelector(`#loop-${cid}`);
  const scrub = card.querySelector(`#scrub-${cid}`);
  const timeDisplay = card.querySelector(`#time-${cid}`);
  const vol = card.querySelector(`#vol-${cid}`);

  state.audioPlayers[cid] = {
    audio,
    playBtn,
    soloBtn,
    loopBtn,
    scrub,
    timeDisplay,
    isPlaying: false,
    isSolo: false,
    isLooping: true,
  };

  playBtn.addEventListener("click", () => {
    if (audio.paused) {
      // Pause any non-solo audio
      Object.entries(state.audioPlayers).forEach(([id, p]) => {
        if (id !== cid && !p.isSolo) {
          p.audio.pause();
          p.isPlaying = false;
          p.playBtn.textContent = "▶";
        }
      });
      audio.play();
      playBtn.textContent = "⏸";
      state.audioPlayers[cid].isPlaying = true;
    } else {
      audio.pause();
      playBtn.textContent = "▶";
      state.audioPlayers[cid].isPlaying = false;
    }
  });

  soloBtn.addEventListener("click", () => {
    const isSolo = !state.audioPlayers[cid].isSolo;
    state.audioPlayers[cid].isSolo = isSolo;
    soloBtn.classList.toggle("active", isSolo);

    if (isSolo) {
      // Pause everything else
      Object.entries(state.audioPlayers).forEach(([id, p]) => {
        if (id !== cid) {
          p.audio.pause();
          p.isPlaying = false;
          p.playBtn.textContent = "▶";
        }
      });
      audio.play();
      playBtn.textContent = "⏸";
      state.audioPlayers[cid].isPlaying = true;
    }
  });

  loopBtn.addEventListener("click", () => {
    audio.loop = !audio.loop;
    state.audioPlayers[cid].isLooping = audio.loop;
    loopBtn.classList.toggle("active", audio.loop);
  });

  vol.addEventListener("input", (e) => {
    audio.volume = parseFloat(e.target.value);
  });

  audio.addEventListener("timeupdate", () => {
    if (!isNaN(audio.duration) && audio.duration > 0) {
      const pct = (audio.currentTime / audio.duration) * 100;
      scrub.value = pct;
      timeDisplay.textContent = `${formatTime(audio.currentTime)} / ${formatTime(audio.duration)}`;
    }
  });

  audio.addEventListener("ended", () => {
    if (!audio.loop) {
      playBtn.textContent = "▶";
      state.audioPlayers[cid].isPlaying = false;
    }
  });

  scrub.addEventListener("input", (e) => {
    if (!isNaN(audio.duration) && audio.duration > 0) {
      audio.currentTime = (parseFloat(e.target.value) / 100) * audio.duration;
    }
  });

  // Attach rating button click handlers
  card.querySelectorAll(".scale-buttons").forEach((btnGroup) => {
    const criteria = btnGroup.getAttribute("data-criteria");
    btnGroup.querySelectorAll(".scale-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = parseInt(btn.getAttribute("data-val"), 10);
        btnGroup.querySelectorAll(".scale-btn").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        currentAns.ratings[cid][criteria] = val;
      });
    });
  });

  return card;
}

function renderPreferenceSection(trial, currentAns) {
  const optionsContainer = document.getElementById("preference-options");
  optionsContainer.innerHTML = "";

  trial.candidates.forEach((c) => {
    const label = document.createElement("label");
    label.className = "pref-label";
    if (currentAns.preferred_candidate === c.candidate_id) {
      label.classList.add("checked");
    }

    label.innerHTML = `
      <input type="radio" name="preferred_candidate" value="${c.candidate_id}" ${
      currentAns.preferred_candidate === c.candidate_id ? "checked" : ""
    }>
      <strong>${c.label}</strong>
    `;

    label.querySelector("input").addEventListener("change", (e) => {
      currentAns.preferred_candidate = e.target.value;
      optionsContainer.querySelectorAll(".pref-label").forEach((l) => l.classList.remove("checked"));
      label.classList.add("checked");

      // Highlight preferred candidate card
      document.querySelectorAll(".candidate-card").forEach((cCard) => {
        cCard.classList.remove("preferred");
      });
      const chosenCard = document.getElementById(`card-${e.target.value}`);
      if (chosenCard) chosenCard.classList.add("preferred");
    });

    optionsContainer.appendChild(label);
  });

  const commentBox = document.getElementById("trial-comment");
  commentBox.value = currentAns.comment || "";
  commentBox.oninput = (e) => {
    currentAns.comment = e.target.value;
  };
}

function validateCurrentTrial() {
  const trial = state.trials[state.currentIndex];
  const ans = state.answers[trial.query_id];

  // Check that all ratings are filled
  for (const c of trial.candidates) {
    const r = ans.ratings[c.candidate_id];
    if (!r.semantic_match || !r.musical_fit || !r.production_usability) {
      alert(`Please rate all 3 criteria for ${c.label} before continuing.`);
      return false;
    }
  }

  // Check preferred candidate
  if (!ans.preferred_candidate) {
    alert("Please select your overall preferred candidate for this query.");
    return false;
  }

  return true;
}

async function submitSession() {
  const confirmed = confirm("Are you ready to submit your full listening evaluation session?");
  if (!confirmed) return;

  const payload = {
    session_id: state.sessionId,
    evaluator_id: state.evaluatorId,
    notes: document.getElementById("trial-comment").value || null,
    trials: state.trials.map((t) => ({
      query_id: t.query_id,
      ratings: state.answers[t.query_id].ratings,
      preferred_candidate: state.answers[t.query_id].preferred_candidate,
      comment: state.answers[t.query_id].comment || null,
    })),
  };

  try {
    const res = await fetch("/api/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || "Submission failed");
    }

    const data = await res.json();
    showCompletionScreen(data);
  } catch (err) {
    alert("Error submitting session: " + err.message);
  }
}

function showCompletionScreen(data) {
  const container = document.querySelector(".container");
  container.innerHTML = `
    <div class="query-card" style="text-align: center; padding: 48px 24px;">
      <h1 style="color: var(--accent-green); margin-bottom: 16px;">✓ Session Submitted Successfully</h1>
      <p style="color: var(--text-muted); font-size: 1.1rem; margin-bottom: 24px;">
        Thank you for completing the MUSA double-blind listening evaluation!
      </p>
      <div style="background: #11141c; display: inline-block; padding: 16px 24px; border-radius: 8px; border: 1px solid var(--card-border); margin-bottom: 32px; text-align: left;">
        <div><strong>Session ID:</strong> <code>${data.session_id}</code></div>
        <div><strong>Evaluator:</strong> <code>${state.evaluatorId}</code></div>
        <div><strong>Total Trials Completed:</strong> <code>${data.trials_recorded}</code></div>
        <div><strong>Output File:</strong> <code>${data.output_path}</code></div>
      </div>
      <div>
        <button class="btn btn-primary" onclick="location.reload()">Start New Session</button>
      </div>
    </div>
  `;
}

function formatTime(seconds) {
  if (isNaN(seconds)) return "0:00";
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs < 10 ? "0" : ""}${secs}`;
}

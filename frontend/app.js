(() => {
  "use strict";

  const $ = (selector) => document.querySelector(selector);
  const canvas = $("#graph");
  const ctx = canvas.getContext("2d");
  let last = null;
  let step = 0;

  function setStatus(message, error = false) {
    const el = $("#status");
    el.textContent = message;
    el.classList.toggle("error", error);
  }

  function resetMetrics() {
    for (const id of ["decision", "activation", "runtime", "expanded", "cost", "regret"]) {
      $(`#${id}`).textContent = "—";
    }
    $("#reason").textContent = "Run an experiment to populate evidence.";
    setStatus("Ready — run an experiment.");
  }

  function draw(data, count = null) {
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    ctx.strokeStyle = "#10202e";
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 36) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y < H; y += 36) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    if (!data) return;

    const pts = (data.trace || []).slice(0, count ?? data.trace.length);
    for (const p of pts) {
      for (const q of p.neighbors || []) {
        const nx = q[0] / data.width * W;
        const ny = q[1] / data.height * H;
        ctx.strokeStyle = "#172736";
        ctx.beginPath();
        ctx.moveTo(p.x / data.width * W, p.y / data.height * H);
        ctx.lineTo(nx, ny);
        ctx.stroke();
      }
    }

    for (const p of pts) {
      const x = p.x / data.width * W;
      const y = p.y / data.height * H;
      ctx.fillStyle = p.state === "expanded" ? "#58d6ff" : p.state === "path" ? "#67e58c" : "#a66cff";
      ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
    }

    if (data.path?.length) {
      ctx.strokeStyle = "#67e58c";
      ctx.lineWidth = 3;
      ctx.beginPath();
      data.path.forEach((p, i) => {
        const x = p[0] / data.width * W;
        const y = p[1] / data.height * H;
        i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
      });
      ctx.stroke();
    }
  }

  async function run() {
    const p = $("#density").value;
    const seed = Number.parseInt($("#seed").value, 10);
    if (!Number.isInteger(seed) || seed < 0) {
      setStatus("Seed must be a non-negative integer.", true);
      return;
    }

    $("#runBtn").disabled = true;
    setStatus("Running PRISM — proposal + exact verification…");
    try {
      const response = await fetch(`/api/run?p=${encodeURIComponent(p)}&seed=${seed}`, {
        headers: { "Accept": "application/json" },
        cache: "no-store"
      });
      const payload = await response.json();
      if (!response.ok || payload.error) throw new Error(payload.error || `HTTP ${response.status}`);

      last = payload;
      step = 0;
      $("#decision").textContent = payload.decision;
      $("#activation").textContent = payload.activated ? "YES" : "NO";
      $("#runtime").textContent = `${Number(payload.runtime_ms).toFixed(3)} ms`;
      $("#expanded").textContent = payload.expanded;
      $("#cost").textContent = payload.cost;
      $("#regret").textContent = `${Number(payload.regret_pct).toFixed(2)}%`;
      $("#reason").textContent = payload.reason;
      setStatus(payload.activated ? "M33 activated and exact verification completed." : "M33 abstained; exact A* remained the safety path.");
      draw(payload);
    } catch (error) {
      last = null;
      step = 0;
      draw(null);
      $("#reason").textContent = `API error: ${error.message || error}`;
      setStatus("The live API did not respond. Check the deployment function.", true);
    } finally {
      $("#runBtn").disabled = false;
    }
  }

  function stepTrace() {
    if (!last) {
      setStatus("Run PRISM first, then step through the trace.", true);
      return;
    }
    const total = (last.trace || []).length;
    if (!total) return;
    step = Math.min(total, step + Math.max(1, Math.floor(total / 12)));
    draw(last, step);
    setStatus(`Trace step ${step}/${total}.`);
  }

  function reset() {
    last = null;
    step = 0;
    $("#density").value = "0.02";
    $("#seed").value = "42";
    draw(null);
    resetMetrics();
  }

  $("#runBtn").addEventListener("click", run);
  $("#stepBtn").addEventListener("click", stepTrace);
  $("#resetBtn").addEventListener("click", reset);
  $("#prof").addEventListener("click", () => {
    document.body.classList.toggle("professor");
    setStatus(document.body.classList.contains("professor") ? "Professor Mode enabled." : "Professor Mode disabled.");
  });

  document.querySelectorAll(".challenge-grid button").forEach((button) => {
    button.addEventListener("click", () => {
      $("#density").value = button.dataset.p;
      document.querySelector("#run").scrollIntoView({ behavior: "smooth", block: "start" });
      run();
    });
  });

  draw(null);
})();

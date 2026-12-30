(() => {
  // Đọc API Endpoint từ window.APP_CONFIG.API_URL (file config.js được sinh khi deploy).
  const API_GW_CACHE_TTL_MS = 300_000;
  const MSSV_REGEX = /^[A-Za-z0-9]{6,12}$/;

  const SUBJECTS = [
    { key: "toan", label: "Toán" },
    { key: "ngu_van", label: "Ngữ văn" },
    { key: "ngoai_ngu", label: "Ngoại ngữ" },
    { key: "vat_ly", label: "Vật lý" },
    { key: "hoa_hoc", label: "Hóa học" },
    { key: "sinh_hoc", label: "Sinh học" },
    { key: "lich_su", label: "Lịch sử" },
    { key: "dia_ly", label: "Địa lý" },
    { key: "gdcd", label: "Giáo dục công dân" },
  ];

  const TIER_CONFIG = {
    API_GW_HIT: {
      badgeClass: "tier-apigw",
      hitNode: "apigw",
      passedNodes: ["client"],
      passedEdges: ["1"],
    },
    REDIS_HIT: {
      badgeClass: "tier-redis",
      hitNode: "redis",
      passedNodes: ["client", "apigw"],
      passedEdges: ["1", "2"],
    },
    DYNAMODB_MISS: {
      badgeClass: "tier-dynamo",
      hitNode: "dynamo",
      passedNodes: ["client", "apigw", "redis"],
      passedEdges: ["1", "2", "3"],
    },
    REDIS_STALE: {
      badgeClass: "tier-stale",
      hitNode: "redis",
      passedNodes: ["client", "apigw"],
      passedEdges: ["1", "2"],
    },
  };

  // DOM
  const lookupForm = document.getElementById("lookupForm");
  const mssvInput = document.getElementById("mssvInput");
  const searchBtn = document.getElementById("searchBtn");
  const btnText = searchBtn.querySelector(".btn-text");
  const spinner = searchBtn.querySelector(".spinner");

  const alertBox = document.getElementById("alertBox");
  const alertTitle = document.getElementById("alertTitle");
  const alertMessage = document.getElementById("alertMessage");

  const statusCard = document.getElementById("statusCard");
  const statusIcon = document.getElementById("statusIcon");
  const statusTitle = document.getElementById("statusTitle");
  const statusDesc = document.getElementById("statusDesc");
  const retryBtn = document.getElementById("retryBtn");
  const statusBadge = document.getElementById("statusBadge");
  const statusTelemetry = document.getElementById("statusTelemetry");

  const ICONS = {
    notFound: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/><path d="M8.5 11h5"/></svg>`,
    serverError: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
  };

  let lastAttemptedMssv = "";

  const resultCard = document.getElementById("resultCard");
  const resultMssv = document.getElementById("resultMssv");
  const tierBadge = document.getElementById("tierBadge");
  const metricLatency = document.getElementById("metricLatency");
  const metricCacheHeader = document.getElementById("metricCacheHeader");
  const pipeline = document.getElementById("pipeline");
  const scoresBody = document.getElementById("scoresBody");
  const subjectCount = document.getElementById("subjectCount");
  const metricAvg = document.getElementById("metricAvg");

  // Lưu MSSV đã gọi trong phiên để nhận diện API_GW_HIT khi gọi lại trong 300s
  const seenMssv = new Map();

  function getApiUrl() {
    const raw = window.APP_CONFIG && typeof window.APP_CONFIG.API_URL === "string"
      ? window.APP_CONFIG.API_URL.trim().replace(/\/+$/, "")
      : "";
    return raw && !raw.includes("<api-id>") ? raw : "";
  }

  function setLoading(isLoading) {
    searchBtn.disabled = isLoading;
    btnText.textContent = isLoading ? "Đang tra..." : "Tra cứu";
    spinner.classList.toggle("hidden", !isLoading);
  }

  function showAlert(title, message) {
    alertTitle.textContent = title;
    alertMessage.textContent = message;
    alertBox.classList.remove("hidden");
  }

  function hideAlert() {
    alertBox.classList.add("hidden");
  }

  function resolveCacheTier(mssv, body) {
    const now = Date.now();
    const source = (body && body.source) || "";
    const prev = seenMssv.get(mssv);

    if (body && (body.stale === true || source === "redis-stale")) {
      seenMssv.set(mssv, { lastTime: now, lastSource: source });
      return "REDIS_STALE";
    }

    if (source === "dynamodb") {
      if (prev && now - prev.lastTime < API_GW_CACHE_TTL_MS) {
        return "API_GW_HIT";
      }
      seenMssv.set(mssv, { lastTime: now, lastSource: source });
      return "DYNAMODB_MISS";
    }

    if (source === "redis") {
      seenMssv.set(mssv, { lastTime: now, lastSource: source });
      return "REDIS_HIT";
    }

    return "DYNAMODB_MISS";
  }

  function renderPipeline(tier) {
    const cfg = TIER_CONFIG[tier] || TIER_CONFIG.DYNAMODB_MISS;
    pipeline.setAttribute("data-tier", tier);

    pipeline.querySelectorAll(".pipe-node").forEach((node) => {
      const id = node.getAttribute("data-node");
      node.classList.toggle("is-hit", id === cfg.hitNode);
      node.classList.toggle("is-passed", cfg.passedNodes.includes(id));
    });

    pipeline.querySelectorAll(".pipe-line").forEach((edge) => {
      const id = edge.getAttribute("data-edge");
      edge.classList.toggle("is-passed", cfg.passedEdges.includes(id));
    });
  }

  function formatScore(val) {
    return Number(val).toFixed(2).replace(/\.00$/, "");
  }

  function renderStatusCard({ variant, titleText, mssvHighlight, desc, badgeText, badgeClass, latencyMs, cacheHeader, showRetry }) {
    resultCard.classList.add("hidden");

    statusIcon.innerHTML = variant === "error" ? ICONS.serverError : ICONS.notFound;
    statusIcon.classList.toggle("is-error", variant === "error");

    statusTitle.textContent = titleText;
    if (mssvHighlight) {
      const span = document.createElement("span");
      span.className = "mono";
      span.textContent = mssvHighlight;
      statusTitle.appendChild(span);
    }

    statusDesc.textContent = desc;
    retryBtn.classList.toggle("hidden", !showRetry);

    statusBadge.textContent = badgeText;
    statusBadge.className = `tier-badge mono ${badgeClass}`;
    statusTelemetry.textContent =
      latencyMs !== null
        ? `${latencyMs} ms · X-Cache: ${cacheHeader || "—"}`
        : "Không nhận được phản hồi";

    statusCard.classList.add("hidden");
    void statusCard.offsetWidth;
    statusCard.classList.remove("hidden");
  }

  function renderResult(data, tier, latencyMs, cacheHeader) {
    statusCard.classList.add("hidden");
    const cfg = TIER_CONFIG[tier] || TIER_CONFIG.DYNAMODB_MISS;

    resultMssv.textContent = data.mssv || "—";
    tierBadge.textContent = tier;
    tierBadge.className = `tier-badge mono ${cfg.badgeClass}`;
    metricLatency.textContent = `${latencyMs} ms`;
    metricCacheHeader.textContent = `X-Cache: ${cacheHeader || "—"}`;

    renderPipeline(tier);

    const scores = data.scores || {};
    const validScores = [];
    scoresBody.innerHTML = "";

    for (const subj of SUBJECTS) {
      const raw = scores[subj.key];
      const hasScore = raw !== undefined && raw !== null && raw !== "" && !Number.isNaN(Number(raw));
      const numVal = hasScore ? Number(raw) : null;
      if (numVal !== null) validScores.push(numVal);

      const tr = document.createElement("tr");

      const tdName = document.createElement("td");
      tdName.className = `subject-name${hasScore ? "" : " is-empty"}`;
      tdName.textContent = subj.label;

      const tdVal = document.createElement("td");
      tdVal.className = `col-score mono ${hasScore ? "score-val" : "score-empty"}`;
      tdVal.textContent = hasScore ? formatScore(numVal) : "—";

      tr.append(tdName, tdVal);
      scoresBody.appendChild(tr);
    }

    if (validScores.length > 0) {
      const avg = validScores.reduce((sum, v) => sum + v, 0) / validScores.length;
      metricAvg.textContent = avg.toFixed(2);
      subjectCount.textContent = `(${validScores.length}/9 môn)`;
    } else {
      metricAvg.textContent = "—";
      subjectCount.textContent = "";
    }

    // Re-trigger subtle entrance animation
    resultCard.classList.add("hidden");
    void resultCard.offsetWidth;
    resultCard.classList.remove("hidden");
  }

  async function lookupMssv(rawMssv) {
    hideAlert();

    const apiUrl = getApiUrl();
    if (!apiUrl) {
      showAlert(
        "Chưa cấu hình API Endpoint",
        "Vui lòng tạo file config.js (từ config.example.js) với ApiInvokeUrl hợp lệ trước khi tra cứu."
      );
      return;
    }

    const mssv = (rawMssv || "").trim();
    if (!MSSV_REGEX.test(mssv)) {
      showAlert(
        "Số báo danh không hợp lệ",
        "Vui lòng nhập từ 6 đến 12 ký tự chữ hoặc số (ví dụ: 01000001)."
      );
      return;
    }

    lastAttemptedMssv = mssv;
    setLoading(true);
    const startedAt = performance.now();

    try {
      const url = `${apiUrl}?mssv=${encodeURIComponent(mssv)}`;
      const response = await fetch(url, {
        method: "GET",
        headers: { Accept: "application/json" },
      });
      const latencyMs = Math.round(performance.now() - startedAt);
      const cacheHeader = response.headers.get("X-Cache-Status");
      const retryAfter = response.headers.get("Retry-After");

      let payload = null;
      try {
        payload = await response.json();
      } catch {
        payload = null;
      }

      if (response.ok && payload) {
        const tier = resolveCacheTier(mssv, payload);
        renderResult(payload, tier, latencyMs, cacheHeader);
        return;
      }

      if (response.status === 404) {
        const isNegativeHit = cacheHeader === "NEGATIVE_HIT";
        renderStatusCard({
          variant: "notfound",
          titleText: "Không tìm thấy số báo danh ",
          mssvHighlight: mssv,
          desc: "Số báo danh này không có trong hệ thống. Vui lòng kiểm tra lại và thử tra cứu lại.",
          badgeText: isNegativeHit ? "NEGATIVE_CACHE_HIT" : "NOT_FOUND",
          badgeClass: isNegativeHit ? "tier-redis" : "tier-notfound",
          latencyMs,
          cacheHeader,
          showRetry: false,
        });
        return;
      }

      if (response.status >= 500 || response.status === 429) {
        const isRateLimit = response.status === 429;
        const waitText = retryAfter ? ` sau ${retryAfter} giây` : " sau vài giây";
        renderStatusCard({
          variant: "error",
          titleText: isRateLimit
            ? "Quá nhiều yêu cầu tra cứu"
            : "Hệ thống đang tạm gián đoạn",
          desc: isRateLimit
            ? `Lưu lượng truy cập đang rất cao. Vui lòng thử lại${waitText}.`
            : `Máy chủ đang quá tải hoặc bảo trì. Vui lòng thử lại${waitText}.`,
          badgeText: isRateLimit ? "RATE_LIMITED" : `HTTP_${response.status}`,
          badgeClass: "tier-error",
          latencyMs,
          cacheHeader,
          showRetry: true,
        });
        return;
      }

      resultCard.classList.add("hidden");
      statusCard.classList.add("hidden");
      const msg = (payload && payload.message) || `Máy chủ trả về mã lỗi HTTP ${response.status}.`;
      const cacheNote = cacheHeader ? ` · X-Cache: ${cacheHeader}` : "";
      showAlert(`HTTP ${response.status}${cacheNote}`, msg);
    } catch {
      renderStatusCard({
        variant: "error",
        titleText: "Không thể kết nối tới máy chủ",
        desc: "Kiểm tra lại kết nối mạng, URL API trong config.js hoặc cấu hình CORS trên API Gateway.",
        badgeText: "NETWORK_ERROR",
        badgeClass: "tier-error",
        latencyMs: null,
        cacheHeader: null,
        showRetry: true,
      });
    } finally {
      setLoading(false);
    }
  }

  // Events
  retryBtn.addEventListener("click", () => {
    if (lastAttemptedMssv) {
      lookupMssv(lastAttemptedMssv);
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== mssvInput) {
      e.preventDefault();
      mssvInput.focus();
      mssvInput.select();
    }
  });

  lookupForm.addEventListener("submit", (e) => {
    e.preventDefault();
    lookupMssv(mssvInput.value);
  });
})();

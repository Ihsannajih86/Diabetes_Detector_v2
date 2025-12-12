// Frontend/js/apiClient.js
// Small, robust API client used by frontend pages.
// It expects window.APP_CONFIG.API_BASE to be set (string). If empty string -> same origin.
const _cfg = window.APP_CONFIG || {};
const API_BASE = (typeof _cfg.API_BASE === "string") ? _cfg.API_BASE.replace(/\/+$/,'') : "";

function _buildUrl(path) {
  if (!path) path = "";
  if (path.startsWith("/")) {
    return `${API_BASE}${path}`;
  }
  return `${API_BASE}/${path}`;
}

async function apiPost(path, body) {
  const url = _buildUrl(path);
  console.log("[apiPost] URL:", url, "BODY:", body);
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  }).catch(err => {
    console.error("[apiPost] network/fetch error:", err);
    throw new Error("Network error (failed to reach backend) — " + err.message);
  });

  let json;
  try {
    json = await res.json();
  } catch (err) {
    // if response not json
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} ${res.statusText}`);
    }
    throw err;
  }

  if (!res.ok) {
    // normalized error message
    throw new Error(json.error || json.message || `HTTP ${res.status}`);
  }
  return json;
}

async function apiGet(path) {
  const url = _buildUrl(path);
  console.log("[apiGet] URL:", url);
  const res = await fetch(url).catch(err => {
    console.error("[apiGet] network error:", err);
    throw new Error("Network error (failed to reach backend) — " + err.message);
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error || `HTTP ${res.status}`);
  return json;
}

// export to global for simple usage
window.apiPost = apiPost;
window.apiGet = apiGet;

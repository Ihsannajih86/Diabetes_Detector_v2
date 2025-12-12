// Frontend/js/resultHandler.js
(function () {
  const qs = id => document.getElementById(id);

  // load stored result & features
  let result = null, features = null;
  try { result = JSON.parse(sessionStorage.getItem("predict_result") || "null"); } catch(e) { result = null; }
  try { features = JSON.parse(sessionStorage.getItem("predict_features") || "{}"); } catch(e) { features = {}; }

  if (!result) {
    alert("Tidak ada hasil prediksi ditemukan — silakan lakukan prediksi terlebih dahulu.");
    window.location.href = "quiz.html";
    return;
  }

  // helper to fetch metadata (uses window.apiGet if defined)
  async function fetchMeta(path) {
    if (window.apiGet && typeof window.apiGet === "function") {
      return window.apiGet(path);
    }
    const base = (window.APP_CONFIG && window.APP_CONFIG.API_BASE) ? window.APP_CONFIG.API_BASE : location.origin;
    const r = await fetch(base + path);
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.json();
  }

  // probability normalization: accept either 0-1 or 0-100 or already pct
  function normalizeProbability(obj) {
    // prefer explicit fields
    if (typeof obj.probability === "number") {
      let p = obj.probability;
      if (p > 1.0) { // already 0-100
        return p / 100.0;
      }
      return p;
    }
    if (typeof obj.probability_pct === "number") {
      // maybe stored as 40.39 meaning percent
      const v = obj.probability_pct;
      if (v > 1) return v / 100.0;
      return v;
    }
    // fallback: try result.prediction_proba (array) or result.probs
    if (Array.isArray(obj.probs) && obj.probs.length) return Number(obj.probs[1] || obj.probs[0] || 0);
    if (Array.isArray(obj.prediction_proba) && obj.prediction_proba.length) return Number(obj.prediction_proba[1] || obj.prediction_proba[0] || 0);
    return 0;
  }

  // fill top text
  const probVal = normalizeProbability(result);
  const probPct = Math.round((probVal * 100 + Number.EPSILON) * 100) / 100;
  qs("label").textContent = result.label || (result.prediction === 1 ? "Diabetes Mellitus" : "Non-Diabetes Mellitus");
  qs("probText").textContent = (Number.isFinite(probPct) ? probPct + "%" : "--%");
  qs("riskText").textContent = (result.prediction === 1) ? "Tingkat risiko: Tinggi" : "Tingkat risiko: Rendah";

  // canonical order of params
  const canonicalOrder = [
    "age","gender","pulse_rate","systolic_bp","diastolic_bp","glucose",
    "height","weight","bmi","family_diabetes","hypertensive","family_hypertension",
    "cardiovascular_disease","stroke"
  ];

  // render param list
  const paramsListEl = qs("paramsList");
  const items = canonicalOrder.map(k => {
    const v = (features && (k in features)) ? features[k] : (result && (k in result) ? result[k] : "");
    const rendered = (v === null || v === undefined || v === "") ? "<em>—</em>" : String(v);
    return `<li><strong style="text-transform:none">${k}</strong>: ${rendered}</li>`;
  }).join("");
  paramsListEl.innerHTML = items;

  // load model meta & show
  (async function loadMeta(){
    const infoModelEl = qs("infoModel");
    try {
      const meta = await fetchMeta("/api/model-info");
      if (!meta) { infoModelEl.innerHTML = "<p>Tidak ada metadata model tersedia.</p>"; return; }

      let html = "";
      html += `<p><strong>Model:</strong> ${meta.model_name || meta.algorithm || "Decision Tree"}</p>`;
      if (meta.test_accuracy !== undefined && meta.test_accuracy !== null) {
        const acc = (typeof meta.test_accuracy === "number") ? (meta.test_accuracy*100).toFixed(2) + "%" : meta.test_accuracy;
        html += `<p><strong>Akurasi (test):</strong> ${acc}</p>`;
      }
      if (meta.trained_at) html += `<p><strong>Latih pada:</strong> ${meta.trained_at}</p>`;

      if (meta.feature_importances && typeof meta.feature_importances === "object") {
        html += "<h4>Feature importance</h4><ul style='margin-left:18px'>";
        const items = Object.entries(meta.feature_importances).sort((a,b)=>b[1]-a[1]).slice(0,10);
        for (const [k,v] of items) {
          const pct = (Number(v) ? (Number(v)*100).toFixed(3) + "%" : String(v));
          html += `<li>${k}: ${pct}</li>`;
        }
        html += "</ul>";
      }
      infoModelEl.innerHTML = html;
    } catch (err) {
      infoModelEl.innerHTML = "<p>Metadata model tidak tersedia.</p>";
      console.debug("loadMeta error:", err);
    }
  })();

  // Recommendations - REMOVED SECTION
  const recoEl = qs("reco");
  // Kosongkan konten rekomendasi klinis
  recoEl.innerHTML = "";

  // NEW: Enhanced PDF Download handler
  const dl = qs("downloadPdf");
  if (dl) {
    dl.addEventListener("click", async function (ev) {
      ev.preventDefault();
      
      // Show loading state
      const originalText = dl.textContent;
      dl.textContent = "Membuat PDF...";
      dl.disabled = true;

      try {
        const base = (window.APP_CONFIG && window.APP_CONFIG.API_BASE) ? window.APP_CONFIG.API_BASE : location.origin;
        
        // Prepare data for PDF
        const pdfData = {
          ...features,
          prediction: result.prediction,
          probability: result.probability || probVal,
          feature_importance: result.feature_importance || {}
        };

        // Try the new PDF endpoint
        const response = await fetch(base + "/api/generate-pdf", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify(pdfData)
        });

        if (response.ok) {
          const blob = await response.blob();
          
          // Check if it's actually a PDF
          if (blob.type === "application/pdf") {
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            
            // Generate filename with timestamp
            const timestamp = new Date().toISOString().slice(0, 10);
            const gender = features.gender || 'unknown';
            const age = features.age || 'unknown';
            a.download = `laporan_diabetes_${age}_${gender}_${timestamp}.pdf`;
            
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            console.log("PDF berhasil diunduh");
          } else {
            throw new Error("Response is not a PDF file");
          }
        } else {
          const errorData = await response.json().catch(() => ({ error: "Unknown error" }));
          throw new Error(errorData.error || `HTTP ${response.status}`);
        }
      } catch (error) {
        console.error("PDF download error:", error);
        
        // Fallback to client-side generation
        if (window.html2canvas && window.jspdf) {
          try {
            const el = document.querySelector(".result-wrap");
            const canvas = await window.html2canvas(el, { 
              scale: 2,
              useCORS: true,
              logging: false
            });
            const img = canvas.toDataURL("image/png");
            const { jsPDF } = window.jspdf;
            const pdf = new jsPDF({ 
              orientation: "portrait", 
              unit: "px", 
              format: [canvas.width, canvas.height] 
            });
            pdf.addImage(img, "PNG", 0, 0, canvas.width, canvas.height);
            pdf.save("prediksi_diabetes_backup.pdf");
            console.log("PDF backup generated successfully");
          } catch (fallbackError) {
            console.error("Backup PDF generation failed:", fallbackError);
            alert("Fitur unduh PDF tidak tersedia. Silakan screenshot halaman ini.\nError: " + error.message);
          }
        } else {
          alert("Fitur unduh PDF tidak tersedia. Silakan screenshot halaman ini.\nError: " + error.message);
        }
      } finally {
        // Restore button state
        dl.textContent = originalText;
        dl.disabled = false;
      }
    });
  }
})();
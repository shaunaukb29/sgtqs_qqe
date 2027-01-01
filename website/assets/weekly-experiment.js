(() => {
  "use strict";

  const PRODUCT = "unspool";
  const PAGE_PATH = window.location.pathname;
  const IS_HOMEPAGE = PAGE_PATH === "/";
  const ENTRY_POINT = PAGE_PATH === "/mp4-mov-checker/" ? "mp4_mov_checker" : "homepage";
  const VARIANT = "tool_first";
  const dataLayer = (window.dataLayer = window.dataLayer || []);
  const trackedFrames = new WeakSet();

  function emit(name, parameters = {}) {
    const event = {
      event: PRODUCT + "_" + name,
      product: PRODUCT,
      page_path: PAGE_PATH,
      entry_point: ENTRY_POINT,
      ...parameters
    };
    if (IS_HOMEPAGE) {
      event.experiment_id = "video_repair_homepage_split_v1";
      event.experiment_variant = VARIANT;
    }
    dataLayer.push(event);
  }

  function bannerKind(element) {
    const kind = Array.from(element.classList).find((name) => name.indexOf("banner-") === 0);
    return kind ? kind.slice("banner-".length) : "unknown";
  }

  function observeOutcome(documentRef, elementId, eventName, classify) {
    const element = documentRef.getElementById(elementId);
    if (!element) return () => {};

    let lastSignature = "";
    const check = () => {
      if (element.style.display === "none" || !element.textContent.trim()) return;
      const kind = bannerKind(element);
      const outcome = classify(kind, element.textContent.toLowerCase());
      if (!outcome) return;
      const signature = kind + ":" + outcome;
      if (signature === lastSignature) return;
      lastSignature = signature;
      emit(eventName, { outcome });
    };

    new MutationObserver(check).observe(element, {
      attributes: true,
      childList: true,
      characterData: true,
      subtree: true
    });

    return () => { lastSignature = ""; };
  }

  function attachToWorkspace(frame) {
    if (trackedFrames.has(frame)) return;
    let frameDocument;
    try {
      frameDocument = frame.contentDocument;
    } catch {
      return;
    }
    if (!frameDocument || !frameDocument.getElementById("file-input")) return;

    trackedFrames.add(frame);
    emit("workspace_loaded");

    const fileInput = frameDocument.getElementById("file-input");
    const dropZone = frameDocument.getElementById("drop-zone");
    let selectedFileCount = 0;
    let lastDiagnosisSignature = "";

    const trackFile = (file) => {
      if (!file) return;
      const name = String(file.name || "").toLowerCase();
      const format = name.endsWith(".mov") ? "mov" : name.endsWith(".mp4") ? "mp4" : "other";
      selectedFileCount += 1;
      lastDiagnosisSignature = "";
      emit("file_selected", { file_format: format });
    };

    fileInput.addEventListener("change", () => trackFile(fileInput.files && fileInput.files[0]));
    if (dropZone) {
      dropZone.addEventListener("drop", (event) => {
        const files = event.dataTransfer && event.dataTransfer.files;
        if (files && files[0]) trackFile(files[0]);
      });
    }

    const diagnosis = frameDocument.getElementById("diag-banner");
    if (diagnosis) {
      new MutationObserver(() => {
        if (diagnosis.style.display === "none" || !diagnosis.textContent.trim()) return;
        const kind = bannerKind(diagnosis);
        const outcomes = {
          ok: "healthy",
          info: "repairable",
          warn: "reference_required",
          err: "unsupported_or_error"
        };
        const outcome = outcomes[kind] || "unknown";
        const signature = selectedFileCount + ":" + outcome;
        if (!selectedFileCount || signature === lastDiagnosisSignature) return;
        lastDiagnosisSignature = signature;
        emit("diagnosis_completed", { diagnosis_outcome: outcome });
      }).observe(diagnosis, {
        attributes: true,
        childList: true,
        characterData: true,
        subtree: true
      });
    }

    const resetVerification = observeOutcome(frameDocument, "verify-banner", "verification_completed", (kind) => ({
      ok: "fully_validated",
      warn: "partially_validated",
      info: "inconclusive",
      err: "invalid_output"
    })[kind] || "unknown");

    const resetExport = observeOutcome(frameDocument, "export-banner", "export_result", (kind, text) => {
      if (kind === "ok") return "saved";
      if (kind === "err") return "failed";
      if (kind === "info") return text.includes("cancel") ? "cancelled" : "download_started";
      return null;
    });

    const repairButton = frameDocument.getElementById("btn-repair");
    if (repairButton) {
      repairButton.addEventListener("click", () => {
        resetVerification();
        emit("recovery_started");
      });
    }

    const exportButton = frameDocument.getElementById("btn-export");
    if (exportButton) {
      exportButton.addEventListener("click", () => {
        resetExport();
        emit("export_requested");
      });
    }
  }

  const frame = document.querySelector('iframe[src^="/repair"]');
  if (!frame) return;
  frame.addEventListener("load", () => attachToWorkspace(frame));
  attachToWorkspace(frame);
})();
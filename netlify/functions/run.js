const crypto = require("crypto");

const ACTIONS_URL = "https://github.com/CoachAJ/bensocialmediahub/actions";
const DISPATCH_URL = "https://api.github.com/repos/CoachAJ/bensocialmediahub/actions/workflows/pipeline.yml/dispatches";
// The one-item pilot needs additional reviewed copy input and stays GitHub-only.
const ALLOWED_MODES = new Set(["all", "shorts", "podcasts", "dry-run", "validate-only", "validate-intake"]);

function response(statusCode, payload, origin = "*") {
  return {
    statusCode,
    headers: {
      "Content-Type": "application/json",
      "Access-Control-Allow-Origin": origin,
      "Access-Control-Allow-Headers": "Content-Type, Authorization",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Vary": "Origin",
    },
    body: JSON.stringify(payload),
  };
}

function matchesToken(provided, expected) {
  if (!provided || !expected) return false;
  const providedBytes = Buffer.from(provided);
  const expectedBytes = Buffer.from(expected);
  return providedBytes.length === expectedBytes.length
    && crypto.timingSafeEqual(providedBytes, expectedBytes);
}

exports.handler = async function(event) {
  const origin = event.headers?.origin || event.headers?.Origin || "*";
  if (event.httpMethod === "OPTIONS") {
    return { ...response(200, {}, origin), body: "" };
  }
  if (event.httpMethod !== "POST") {
    return response(405, { success: false, error: "POST is required." }, origin);
  }

  const triggerToken = process.env.RUN_TRIGGER_TOKEN;
  if (!triggerToken) {
    return response(503, {
      success: false,
      error: "The operator trigger is not configured. Use GitHub Actions to start a run.",
      actions_url: ACTIONS_URL,
    }, origin);
  }

  const authorization = event.headers?.authorization || event.headers?.Authorization || "";
  const providedToken = authorization.startsWith("Bearer ") ? authorization.slice(7) : "";
  if (!matchesToken(providedToken, triggerToken)) {
    return response(401, { success: false, error: "Operator authentication required." }, origin);
  }

  let body;
  try {
    const rawBody = event.isBase64Encoded
      ? Buffer.from(event.body || "", "base64").toString("utf-8")
      : event.body || "";
    body = JSON.parse(rawBody);
  } catch {
    return response(400, { success: false, error: "A valid JSON request body is required." }, origin);
  }

  const mode = body?.mode;
  if (!ALLOWED_MODES.has(mode)) {
    return response(400, { success: false, error: "Unsupported pipeline mode." }, origin);
  }

  const ghToken = process.env.GH_PAT || process.env.GITHUB_TOKEN;
  if (!ghToken) {
    return response(503, {
      success: false,
      error: "GitHub dispatch is not configured.",
      actions_url: ACTIONS_URL,
    }, origin);
  }

  try {
    const res = await fetch(DISPATCH_URL, {
      method: "POST",
      headers: {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": `Bearer ${ghToken}`,
        "User-Agent": "PharmacistBen-MasterHub-Netlify",
      },
      body: JSON.stringify({
        ref: "main",
        inputs: { mode },
      }),
    });

    if (res.status === 204 || res.ok) {
      return response(200, {
        success: true,
        dispatched: true,
        mode,
        message: `Successfully dispatched the pipeline in '${mode}' mode.`,
        actions_url: ACTIONS_URL,
      }, origin);
    }

    const errText = (await res.text()).slice(0, 1000);
    return response(res.status, {
      success: false,
      error: `GitHub API error (${res.status}): ${errText}`,
      actions_url: ACTIONS_URL,
    }, origin);
  } catch (err) {
    return response(500, {
      success: false,
      error: "GitHub dispatch failed.",
      actions_url: ACTIONS_URL,
    }, origin);
  }
};

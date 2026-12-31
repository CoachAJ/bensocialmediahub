exports.handler = async function(event, context) {
  const headers = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET, OPTIONS"
  };

  if (event.httpMethod === "OPTIONS") {
    return { statusCode: 200, headers, body: "" };
  }
  if (event.httpMethod !== "GET") {
    return {
      statusCode: 405,
      headers,
      body: JSON.stringify({ success: false, error: "GET is required." })
    };
  }

  let manifestCounts = {
    existing_shorts: 0,
    podcast_episodes: 0,
    quizzes: 0
  };

  // 1. Fetch live manifest from GitHub repo
  try {
    const rawManifestUrl = "https://raw.githubusercontent.com/CoachAJ/bensocialmediahub/main/data/processed.json";
    const res = await fetch(rawManifestUrl);
    if (res.ok) {
      const data = await res.json();
      manifestCounts.existing_shorts = (data.existing_shorts || []).length;
      manifestCounts.podcast_episodes = (data.podcast_episodes || []).length;
      manifestCounts.quizzes = Math.max(manifestCounts.podcast_episodes, 0);
    }
  } catch (err) {
    console.warn("Could not fetch raw manifest from GitHub:", err);
  }

  // Do not infer queue counts from placeholders or the retired Buffer REST API.
  const bufferQueues = {
    tiktok: { count: null, limit: 10, status: "unknown" },
    instagram: { count: null, limit: 10, status: "unknown" },
    x: { count: null, limit: 10, status: "unknown" }
  };

  const responsePayload = {
    queues: bufferQueues,
    manifest: manifestCounts,
    health: {
      gemini: Boolean(process.env.GEMINI_API_KEY),
      buffer: null,
      drive: Boolean(process.env.GDRIVE_EXISTING_FOLDER_ID || process.env.GDRIVE_SERVICE_ACCOUNT_JSON),
      rss: true
    },
    current_status: "idle",
    deployment: "Netlify Cloud Master Hub"
  };

  return {
    statusCode: 200,
    headers,
    body: JSON.stringify(responsePayload)
  };
};

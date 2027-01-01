const headers = {
  "Content-Type": "application/json",
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
  "Allow": "GET, OPTIONS",
};

exports.handler = async function(event) {
  if (event.httpMethod === "OPTIONS") {
    return { statusCode: 200, headers, body: "" };
  }
  if (event.httpMethod !== "GET") {
    return {
      statusCode: 405,
      headers,
      body: JSON.stringify({ configured: false, error: "GET is required." }),
    };
  }

  const folderId = (process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID || "").trim();
  if (!folderId) {
    return {
      statusCode: 200,
      headers,
      body: JSON.stringify({ configured: false }),
    };
  }

  return {
    statusCode: 200,
    headers,
    body: JSON.stringify({
      configured: true,
      folderUrl: `https://drive.google.com/drive/folders/${encodeURIComponent(folderId)}`,
    }),
  };
};

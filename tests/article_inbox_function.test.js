const assert = require("node:assert/strict");
const test = require("node:test");
const { handler } = require("../netlify/functions/article-inbox");

async function withFolderId(folderId, callback) {
  const previous = process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID;
  if (folderId === undefined) delete process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID;
  else process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID = folderId;

  try {
    await callback();
  } finally {
    if (previous === undefined) delete process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID;
    else process.env.GDRIVE_ARTICLE_INBOX_FOLDER_ID = previous;
  }
}

test("reports an unconfigured private inbox without exposing credentials", async () => {
  await withFolderId(undefined, async () => {
    const result = await handler({ httpMethod: "GET" });
    const payload = JSON.parse(result.body);
    assert.equal(result.statusCode, 200);
    assert.equal(payload.configured, false);
    assert.equal(payload.folderUrl, undefined);
  });
});

test("returns a Google Drive folder link when the inbox is configured", async () => {
  await withFolderId("private-folder-id", async () => {
    const result = await handler({ httpMethod: "GET" });
    const payload = JSON.parse(result.body);
    assert.equal(result.statusCode, 200);
    assert.equal(payload.configured, true);
    assert.equal(payload.folderUrl, "https://drive.google.com/drive/folders/private-folder-id");
  });
});

test("rejects write methods because the page only links to Drive", async () => {
  await withFolderId("private-folder-id", async () => {
    const result = await handler({ httpMethod: "POST" });
    assert.equal(result.statusCode, 405);
  });
});

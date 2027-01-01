const assert = require("node:assert/strict");
const test = require("node:test");
const { handler } = require("../netlify/functions/stats");

test("reports Buffer queue status as unknown without calling the retired REST API", async () => {
  const previousToken = process.env.BUFFER_ACCESS_TOKEN;
  const originalFetch = global.fetch;
  const urls = [];
  process.env.BUFFER_ACCESS_TOKEN = "test-buffer-key";
  global.fetch = async url => {
    urls.push(String(url));
    return {
      ok: true,
      json: async () => ({ existing_shorts: [], podcast_episodes: [] }),
    };
  };

  try {
    const result = await handler({ httpMethod: "GET", headers: {} });
    const payload = JSON.parse(result.body);
    assert.equal(payload.queues.tiktok.status, "unknown");
    assert.equal(payload.queues.tiktok.count, null);
    assert.equal(payload.health.buffer, null);
    assert.equal(payload.health.drive, null);
    assert.equal(payload.health.rss, null);
    assert.equal(urls.length, 1);
    assert.match(urls[0], /raw\.githubusercontent\.com/);
  } finally {
    global.fetch = originalFetch;
    if (previousToken === undefined) delete process.env.BUFFER_ACCESS_TOKEN;
    else process.env.BUFFER_ACCESS_TOKEN = previousToken;
  }
});

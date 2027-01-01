const assert = require("node:assert/strict");
const test = require("node:test");
const { handler } = require("../netlify/functions/run");

function withEnvironment(values, callback) {
  const previous = {};
  for (const key of Object.keys(values)) {
    previous[key] = process.env[key];
    if (values[key] === undefined) delete process.env[key];
    else process.env[key] = values[key];
  }
  return Promise.resolve()
    .then(callback)
    .finally(() => {
      for (const key of Object.keys(values)) {
        if (previous[key] === undefined) delete process.env[key];
        else process.env[key] = previous[key];
      }
    });
}

function event(method = "POST", body = {}, token = "") {
  return {
    httpMethod: method,
    headers: token ? { authorization: `Bearer ${token}` } : {},
    body: JSON.stringify(body),
  };
}

test("rejects non-POST requests", async () => {
  const result = await handler(event("GET"));
  assert.equal(result.statusCode, 405);
});

test("rejects unauthenticated trigger requests without dispatching", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: "expected", GH_PAT: "github-test-token" },
    async () => {
      const originalFetch = global.fetch;
      let called = false;
      global.fetch = async () => {
        called = true;
        return { status: 204, ok: true };
      };
      try {
        const result = await handler(event("POST", { mode: "all" }));
        assert.equal(result.statusCode, 401);
        assert.equal(called, false);
      } finally {
        global.fetch = originalFetch;
      }
    },
  );
});

test("dispatches dry-run as dry-run after operator authentication", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: "expected", GH_PAT: "github-test-token" },
    async () => {
      const originalFetch = global.fetch;
      let dispatchBody;
      global.fetch = async (_url, options) => {
        dispatchBody = JSON.parse(options.body);
        return { status: 204, ok: true };
      };
      try {
        const result = await handler(event("POST", { mode: "dry-run" }, "expected"));
        assert.equal(result.statusCode, 200);
        assert.equal(dispatchBody.inputs.mode, "dry-run");
        assert.equal(JSON.parse(result.body).dispatched, true);
      } finally {
        global.fetch = originalFetch;
      }
    },
  );
});

test("dispatches validate-only without altering the requested mode", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: "expected", GH_PAT: "github-test-token" },
    async () => {
      const originalFetch = global.fetch;
      let dispatchBody;
      global.fetch = async (_url, options) => {
        dispatchBody = JSON.parse(options.body);
        return { status: 204, ok: true };
      };
      try {
        const result = await handler(event("POST", { mode: "validate-only" }, "expected"));
        assert.equal(result.statusCode, 200);
        assert.equal(dispatchBody.inputs.mode, "validate-only");
      } finally {
        global.fetch = originalFetch;
      }
    },
  );
});

test("dispatches read-only article inbox validation without Buffer publishing", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: "expected", GH_PAT: "github-test-token" },
    async () => {
      const originalFetch = global.fetch;
      let dispatchBody;
      global.fetch = async (_url, options) => {
        dispatchBody = JSON.parse(options.body);
        return { status: 204, ok: true };
      };
      try {
        const result = await handler(event("POST", { mode: "validate-intake" }, "expected"));
        assert.equal(result.statusCode, 200);
        assert.equal(dispatchBody.inputs.mode, "validate-intake");
      } finally {
        global.fetch = originalFetch;
      }
    },
  );
});

test("rejects invalid modes", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: "expected", GH_PAT: "github-test-token" },
    async () => {
      for (const mode of ["publish-everything", "pilot"]) {
        const result = await handler(event("POST", { mode }, "expected"));
        assert.equal(result.statusCode, 400);
      }
    },
  );
});

test("fails closed when the operator trigger secret is absent", async () => {
  await withEnvironment(
    { RUN_TRIGGER_TOKEN: undefined, GH_PAT: "github-test-token" },
    async () => {
      const result = await handler(event("POST", { mode: "all" }, "anything"));
      assert.equal(result.statusCode, 503);
    },
  );
});

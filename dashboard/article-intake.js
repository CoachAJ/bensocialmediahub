const inboxLink = document.getElementById("drive-inbox-link");
const inboxStatus = document.getElementById("inbox-status");

function setInboxUnavailable(message, state = "pending") {
  inboxLink.removeAttribute("href");
  inboxLink.setAttribute("aria-disabled", "true");
  inboxLink.setAttribute("tabindex", "-1");
  inboxLink.classList.add("is-disabled");
  inboxStatus.textContent = message;
  inboxStatus.dataset.state = state;
}

async function loadArticleInbox() {
  setInboxUnavailable("Checking the private inbox...", "checking");

  try {
    const response = await fetch("/api/article-inbox", {
      headers: { Accept: "application/json" },
      cache: "no-store",
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    if (!data.configured || !data.folderUrl) {
      setInboxUnavailable(
        "The Drive folder has not been connected yet. The operator must configure the inbox before uploads can begin.",
      );
      return;
    }

    inboxLink.href = data.folderUrl;
    inboxLink.target = "_blank";
    inboxLink.rel = "noopener noreferrer";
    inboxLink.removeAttribute("aria-disabled");
    inboxLink.removeAttribute("tabindex");
    inboxLink.classList.remove("is-disabled");
    inboxStatus.textContent = "Private Drive link is ready. Google Drive controls who can open it.";
    inboxStatus.dataset.state = "ready";
  } catch {
    setInboxUnavailable(
      "The inbox could not be checked. No files were uploaded; try again or contact the operator.",
      "error",
    );
  }
}

loadArticleInbox();

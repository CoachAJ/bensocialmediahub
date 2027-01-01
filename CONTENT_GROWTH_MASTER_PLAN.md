# Pharmacist Ben Content and Reach System

Status: working operating plan

## Mission

Help more people discover, read, watch, and understand Pharmacist Ben Fuchs's
original work, then direct them to the properties managed for him. The system
should make publishing more consistent without making AI the author, editor of
record, or authority on health claims.

The primary measure of success is qualified, attributable attention to Ben's
work and properties, not the number of posts or the promotion of a particular
show.

## Operating Principles

1. **Ben first.** Promote Ben's authorship, ideas, interviews, articles, and
   appearances. Feed freshness is an ingestion signal, not campaign strategy.
   The current Hub round-robins available episodes across feeds, so a more
   active feed can consume more processing slots without being the strategic
   objective. Decide whether to package an item based on Ben's contribution,
   rights, and value to his audience. Do not make another show's promotion the
   post's purpose by default.
2. **Source is immutable.** Keep the uploaded original file unchanged. Record
   its exact-byte SHA-256 hash, source name, Drive/file ID, received time, and
   version. Any change to the original creates a new version and hash.
3. **Packaging is separate.** Store AI-created titles, descriptions, tags,
   summaries, excerpts, FAQs, image prompts, alt text, and platform drafts as
   separate, clearly labeled review artifacts. Never write them back into
   Ben's source article.
4. **Do not manufacture evidence.** Preserve Ben's words and any citations he
   supplied. External sources are not a prerequisite for publishing an
   unchanged Ben-authored article or for AEO/GEO; add them only when they
   materially help readers and are properly reviewed. Automated checks may
   report whether a link or identifier resolves; they cannot establish that a
   source supports a claim. Never invent or silently add citations.
5. **Images are not evidence.** Generated art should be polished and
   on-brand, but must not depict an unverified mechanism or treatment as
   established science. Preserve image source, license, prompt, and review
   disposition. Route literal scientific diagrams and uncertain rights to a
   human; approved abstract brand artwork can use a constrained automated
   path. Alt text describes the image, not a health outcome.
6. **Make authority verifiable.** Build recognition through Ben's original
   body of work, accurate credentials, citations, interviews, and a clear
   author profile. Do not put unverified superlatives, credentials,
   endorsements, or testimonials into metadata or schema.
7. **No ranking promises.** AEO/GEO are discoverability practices, not
   guarantees that a search engine or AI system will cite or recommend a page.
8. **Automate routine work; review exceptions.** An upload to a designated
   Ben-only inbox can authorize publishing the unchanged source under an
   agreed policy. Deterministic checks can auto-publish low-risk technical
   packaging. Route generated material to a human only when it adds or
   changes a health claim, presents uncertain citations, makes a product or
   treatment assertion, changes verified author details, or uses a
   questionable image or license. Start with a calibration sample and
   continue risk-based spot checks; Ben should not have to re-approve every
   unchanged article or routine post.

## Property and Channel Map

Maintain a private registry with one row per property or channel:

- Owner and authorized operator
- Intended audience and purpose
- Whether it is canonical, an education/conversion destination, or a
  distribution channel
- Allowed content types and publishing method
- Canonical-link, indexing, and disclosure rules
- Verified author/profile details and approved calls to action

Initial recommendation:

- Treat `pharmacistben.com` as the public author and canonical article hub.
- Treat `pharmacistbensacademy.com` as a separate learning, archive, or
  conversion destination where relevant.
- Add any other managed domains only after confirming their owner, purpose,
  editorial role, and indexing policy. Do not syndicate to every domain merely
  because it appears in an old blueprint.

The existing Buffer workspace appears intended for TikTok, Instagram, and X;
verify the live connections before relying on that mapping. A second Buffer
workspace can add three more channels. Initial candidates to assess are a
Facebook Page, YouTube Shorts, and a LinkedIn Page/profile. Select based on
Ben's audience, account ownership, platform rules, and Buffer's current
publishing support. Use distinct credentials and explicit channel allowlists
for the two workspaces; do not share or expose tokens in the dashboard.

## Recommended Content Flow

### 1. Private Intake

Start with a dedicated private Google Drive folder named for Ben's article
inbox. It is the lowest-friction pilot because the existing Hub already has
Google Drive integration. A custom upload portal can follow if Drive proves
awkward.

Accept a small, explicit set of formats such as `.docx`, `.md`, and `.txt`.
Keep the uploaded file in a private, read-only source archive. Reject unsafe
filenames, enforce storage limits, detect duplicates by content hash, and
never treat a filename or folder scan as proof that an article is approved.
Define the inbox policy with Ben so that submitting an item clearly means
"publish this unchanged original and prepare its distribution package." If
text extraction from a document is incomplete or ambiguous, pause that item
for an exception review instead of publishing a damaged conversion.

### 2. Archive Backfill (Approximately 500 Articles)

Treat the archive as a controlled migration, not a batch of 500 social posts:

- Inventory all files first; record source format, exact hash, known original
  URL, author, and publication date when available.
- Detect exact duplicates by hash and flag near-duplicates or revised
  versions for grouping. Preserve every supplied original.
- Never infer a publication date from a file's modified time. If the date is
  unknown, keep it unknown or label the page as an archive item without
  inventing a date.
- Build the canonical archive and its sitemap in manageable batches. Verify
  article count, text extraction, stable URLs, and duplicate handling before
  releasing each batch.
- Do not dump 500 entries into social queues. Make the complete archive
  discoverable on the site, then release a measured, sustainable cadence of
  evergreen features and related media. Use performance and audience response
  to tune that cadence.

### 3. RSS and Property Syndication

Publish an approved-article feed from the canonical hub, for example
`https://pharmacistben.com/feed.xml`, after the article publisher is in place.
Each item should have a stable GUID, title, accurate author/date metadata,
category/tags, a short policy-checked excerpt, canonical URL, and an approved
sharing image. The primary feed should contain a recent window of approved
articles (for example, the latest 20-50); the site archive and sitemap should
cover all 500.

Do not expect a normal RSS reader to ingest a 500-item back-catalog from a
recent-items feed. Run a separate, one-time backfill per authorized property
in controlled batches, record which items each property received, and then
use the normal feed for future articles. A full-text feed should be an
explicit opt-in for a property with a deliberate indexing policy.

Use that feed to populate article cards or summaries on other managed
properties and as an input to the Buffer distribution worker. RSS is a
syndication format, not a guarantee that every website or social platform will
post automatically; each destination needs a supported consumer or adapter.
Default partner copies to an excerpt and a clear link to the canonical
article. If a managed property needs full text, configure its indexing and
canonical behavior deliberately; do not assume a cross-domain canonical tag
alone will prevent duplication.

Optional category or media feeds can be added when there is a clear use case.
Do not mix an unrelated show's feed into Ben's article feed. Include a media
item only when the clip is approved, attributable to Ben, and cleared for
distribution.

### 4. Packaging and Exception Review

For each new source, prepare a separate package containing:

- Original filename, source ID, receipt date, and SHA-256 hash
- Suggested title, description, slug, tags, category, and internal links
- Short, source-grounded excerpts and channel-specific draft copy
- Optional question/FAQ suggestions, each linked to relevant source passages
- Existing cited URLs, DOI/PMID identifiers, and link-resolution results
- A machine-generated exception report for new or ambiguous claims; link
  resolution is not evidence that a source supports a claim
- Image concepts, proposed crops, accurate alt-text drafts, and rights
  provenance
- Model/provider, prompt version, generation time, and review disposition

The AI may propose packaging; it may not produce a replacement article body.
Prefer exact excerpts or copy linked to passages in the original. Permit
automatic release only for items that pass the agreed source-grounding,
format, duplicate, claims, and destination rules. A review screen is for
exceptions and spot checks, with clear accept, edit, reject, and
needs-review actions.

### 5. Canonical Publication

Publish the approved original article on the primary hub first. Preserve its
body exactly as received unless Ben supplies a new source version. Put
technical metadata around the article, not into it.

Use the current static-site architecture and `build.mjs`; do not migrate to
Astro for this project. Each article page should have a stable URL, accurate
title and description, visible author and sources, appropriate article/author
structured data that matches the page, crawlable internal links, sitemap
coverage, and a useful sharing image.

### 6. Platform Distribution

Create a distinct policy-checked package for each destination:

- Short excerpt or quotation card linking to the canonical article
- Platform-specific caption and call to action
- Appropriate image/video crop and accurate description
- UTM-tagged canonical link where the destination permits it
- Required disclosure, attribution, and indexing settings

Default to excerpts and links. Publish full text on a partner property only
when ownership, platform rules, and indexing behavior are understood. Do not
rely on cross-domain canonical tags as a universal duplicate-content fix.

Use Buffer for the connected social channels rather than building a direct X
API dependency just to publish there. Keep each Buffer account and its channel
mapping separate. Do not dispatch to a channel that is not explicitly
allowlisted and approved for that content.

## Content Ledger and Delivery States

Track the source item and each destination independently. A single global
"processed" boolean is not sufficient.

Suggested source states:

`received -> hash_verified -> source_authorized -> package_ready ->
policy_checked -> auto_approved | review_exception -> canonical_published`

Suggested per-channel states:

`not_selected | awaiting_approval | policy_approved | approved_by_reviewer |
queued | draft_needs_action | published | verified | deferred | failed`

Record the source hash, package version, policy version, review disposition
(automatic or human), channel, actual Buffer response, post ID, published
URL, attempt count, timestamps, and last error.
Use an idempotency key derived from the source version, package version, and
channel so retries do not create duplicates.

Important status rules:

- A generated file is not an approved package.
- A Buffer draft is not a queued post.
- A queued post is not a published post.
- A successful workflow run is not proof of publication.
- Mark a destination `published` or `verified` only from platform evidence.
- Queue/API lookup failures are `unknown` or `failed`, never an assumed empty
  queue.

For the first release, use one serialized publisher and a private ledger.
The existing Google Sheets integration can be evaluated as the operator-facing
ledger, but keep durable per-channel states and enforce a single writer. Do
not place unpublished article content, credentials, or private review notes
in a public repository.

## Monitoring and Alerts

Show these counts separately in the dashboard and daily report:

- Sources discovered and their last successful scan
- Packages awaiting review
- Approved items ready to publish
- Posts queued, drafts awaiting action, posts published, and posts verified
- Deferred/failed items with concise reasons
- Queue depth and connection health per Buffer workspace/channel

Alert the operator when:

- A scheduled run fails, times out, or completes with zero work while approved
  items are waiting
- No post is verified for seven days while approved items remain
- A queue is full or a draft/queued item remains stuck beyond its threshold
- A source feed or Drive scan fails, or an expected source stops updating
- Credentials, channel authorization, media hosting, or a reporting webhook
  fails
- The platform reports a post failure or the published URL cannot be verified

Keep alerts actionable and deduplicated. The report should name the affected
item and destination, state what the system tried, and give a safe next step.
Never include secret values in logs or alerts.

## Current Hub: Keep, Rework, Pause

Keep and adapt where useful:

- Buffer publishing as the social distribution layer
- Video cutter and audiogram renderer for approved Ben content
- Google Drive as a possible private intake location
- The dashboard concept and existing Google Sheets reporting path
- Article/image packaging and platform variants as separate artifacts

Rework before relying on it:

- Keep the campaign Ben-first. Treat feed activity as source availability,
  not a measure of which show deserves promotion; verify Ben's contribution
  and distribution rights for each item.
- Replace "run succeeded" and "Scheduled" labels with accurate states based
  on actual platform responses.
- Do not count Buffer drafts as published or as a successful delivery.
- Add source-grounded policy checks, exception review, and per-channel
  idempotent state.
- Protect the publishing trigger with real authentication; CORS is not
  access control. Make dry-run incapable of sending posts.
- Make queue lookup errors fail closed, and add alerts for zero-dispatch runs.
- Pass the intended Drive credential securely in the cloud workflow and
  include its required dependencies.
- Escape generated HTML, pin build dependencies, and retain image
  attribution/license provenance.

Keep unattended posting paused until the media failures and draft fallback
are corrected, the old failed items are reconciled, and a non-publishing
validation passes. Do not run a test that can enqueue or publish real
content.

## Phased Rollout

### Phase 0: Status as of 2026-12-31

Confirmed during read-only review:

- GitHub scheduled run 122 completed successfully on Dec. 30. The latest
  remote `data/processed.json` update is Dec. 5 (75 podcast IDs, 5 shorts);
  the later Dec. 30 automation commit changed quiz files, not that manifest.
- Run 122 found two new RSS episodes and attempted to process them. Buffer
  CLI dispatches failed because the CLI had no default organization
  configured; the legacy `/1` REST fallback returned HTTP 401. The workflow
  does provide `BUFFER_ORGANIZATION_ID`, but it never configures that ID in
  the CLI before creating posts. The workflow still ended green.
- That run also reported that the Google Drive service account was not
  configured and found zero new shorts. A separate episode hit FFmpeg
  `utf-8` decode errors and was deferred for retry.
- Buffer's Sent view shows the latest post on Dec. 6 and its weekly pulse
  shows zero posts for Dec. 27-31.
- Buffer has 142 unscheduled drafts and 12 queue entries marked not published
  and errored: 10 TikTok, 1 Instagram, and 1 X. Visible errors cite video
  processing delays, media specifications, and an X publish error.
- Buffer reports 3/3 channels connected on its Free plan. This is not proof
  every platform publishing request is healthy, but there is no obvious
  disconnected-channel banner.
- The repository's default RSS endpoints respond, but they are uneven:
  Pharmacist Ben's Bytes has a latest item dated Apr. 27, 2026; The Mineral
  Way has a latest item dated Dec. 8, 2026; the Art of Aging Well feed
  exposes 20 items without item-level publication dates. The pipeline
  round-robins new entries, so feed freshness can explain which source is
  repeatedly available without implying it is the campaign objective.

Interpretation: the primary confirmed blocker is a Buffer adapter
configuration/API mismatch in GitHub Actions: the modern CLI is not given its
default organization, while the fallback still calls the legacy `/1` REST
API and receives HTTP 401. This does not by itself prove that the Buffer UI
session or the CLI API key is invalid. Buffer's connected-channel status in
the user interface is separate from the CLI organization configuration. The
older Buffer queue also contains platform media failures, and the code can
misclassify a successfully created draft as success, but the Dec. 30 log does
not prove that those 142 drafts came from that run. The default feed check
does not prove the workflow uses those exact URLs if repository secrets
override them.

No posts were retried, edited, deleted, or moved during this inspection.
Before resuming unattended posting, configure the CLI's organization in the
workflow, replace the legacy REST fallback with a supported Buffer API path,
correct status reporting, and address the media/FFmpeg errors. Verify the
Buffer API key through the supported CLI path without exposing it. Do not
bulk-retry or clear the current Buffer backlog as part of diagnosis.

### Hub Hardening and Intake Portal Status

The hardening, intake, pilot, and article-site changes are pushed to `main`.
The owner ran `validate-only` successfully: Buffer read access and queue checks
passed for three channels; the run did not process or queue content. GitHub
Actions also ran `validate-intake` successfully and confirmed read-only access
to the private article folder without listing or downloading files.
`ENABLE_UNATTENDED_POSTING` is unset. A single homepage X post was later
published manually in Buffer. That confirms the Buffer web UI can publish, but
it does not test the GitHub Actions CLI write path. The public `/articles/` and
`/feed.xml` routes return HTTP 200; the Netlify dashboard's environment and
latest deployment have not been independently verified.

- GitHub Actions configures the Buffer CLI's default organization and checks
  the CLI before processing. The publisher uses the CLI only; it no longer
  falls back to the legacy `/1` REST API, creates drafts as a fallback, or
  reports a missing credential as a mock success.
- Queue lookup fails closed when the CLI cannot verify a count. Successful
  responses are logged as `Queued`, not `Published`. Delivery records are
  tracked by source unit and channel so a channel already accepted by Buffer
  is not sent again when another channel fails. Timed-out or draft outcomes
  are held for reconciliation rather than retried automatically.
- The pipeline returns a failing process status for delivery or processing
  problems instead of ending every run green. The explicit `dry-run` mode is
  a safe no-op. Scheduled workflow runs remain paused unless the repository
  variable `ENABLE_UNATTENDED_POSTING` is explicitly set to `true`.
- The `validate-only` mode runs the read-only Buffer organization/queue
  preflight and exits before Drive/RSS processing or post creation.
- `GDRIVE_SERVICE_ACCOUNT_JSON` is passed from GitHub Actions secrets without
  printing or committing its value. FFmpeg subprocess output decodes with
  replacement for invalid UTF-8 while retaining nonzero-exit diagnostics.
- The Netlify run endpoint now requires an operator token, accepts POST only,
  validates the selected mode, and preserves `dry-run`. The dashboard queue
  readout no longer uses placeholder counts or the retired Buffer endpoint;
  it reports unavailable until a supported read-only source is connected.
- The Article Desk page opens a private Drive inbox when configured. It does
  not accept or store files itself. A read-only `validate-intake` mode checks
  that the configured folder is an active Drive folder without listing or
  downloading its contents.
- The separate PharmacistBen.com site now has a polished `/articles/` archive,
  a static article-page generator, and an excerpt-first `/feed.xml`. Entries
  require an explicit `published` state, a stable slug, and a known date; raw
  HTML is not accepted. The public catalog is empty, the RSS feed has no
  article items, and Drive uploads do not populate or publish it yet.
- Manual workflow dispatch defaults to `validate-only`, and runs are
  serialized to avoid concurrent manifest and queue updates.
- A GitHub-only `pilot` mode now gates a single text-only X post behind exact
  operator-entered copy (280 characters maximum, exactly one canonical
  PharmacistBen.com URL), an explicit approval checkbox, the expected channel
  name, a verified queue, and exactly one configured X channel. It bypasses
  Drive/RSS/media ingestion and uses the delivery ledger to avoid queuing the
  same copy twice. This mode has only been tested with mocked Buffer
  responses; no live pilot post has been sent through the pipeline.
- GitHub Actions now receives a concise run summary with mode, source count,
  Buffer attempts/acceptances, and issue count. Queue and service-health
  indicators remain unknown until they can be verified; this is not yet a
  monitor that reconciles a queued post against a platform's Sent history.

Focused Python and Node tests use mocked Buffer/GitHub responses. The latest
local Hub checks pass: 28 Python tests, 11 Node tests, workflow YAML parsing,
and `git diff --check`. The website also passes `npm ci`, build, formatting,
and audit; Playwright reports 55 passed and 3 expected skips. No pipeline
publish test has been run through the GitHub Actions CLI. The manually
published X post did not use the pipeline. The old Buffer drafts and failed
entries remain untouched. Keep unattended posting disabled until a bounded
pipeline write test, media review, and backlog reconciliation are complete.
The Netlify dashboard needs a server-side `RUN_TRIGGER_TOKEN` configured
before its manual trigger can be used.

### Article Inbox Location

Use the private folder in the Google Drive account managed for Ben:

`My Drive / Pharmacist Ben Article Inbox`

The folder is private and separate from `GDRIVE_EXISTING_FOLDER_ID`, which is
for the existing short-video intake. It is shared with Ben's upload account as
Editor and the article-intake service account as Viewer. The folder ID and
service-account credential are configured in GitHub Actions Secrets, and the
cloud `validate-intake` run passed. The folder ID still needs to be present in
Netlify's server-side environment variables for the Article Desk link. The
current Article Desk is a doorway to Drive, not a direct-upload service or an
article publisher.

### Phase 1: Secure and Stabilize

The pushed hardening, Buffer read-only validation, private Drive setup, and
cloud `validate-intake` run are complete. Remaining work: verify the Netlify
deployment and set the Article Desk folder ID there, add actionable run
reporting/alerts, and test one bounded pipeline write using a newly approved
source. Do not enable unattended posting or run the legacy `all` mode as a
test. Separate feed freshness from campaign priorities and confirm Ben's
contribution and distribution rights for each source before packaging it.

### Checklist #6: Distribution and Alerts

The safe foundation is in place: pipeline runs are serialized, a GitHub
summary reports each run, and the dashboard does not invent queue or service
health values. Remaining checklist #6 work depends on content and account
setup:

- The canonical article archive, static detail-page generator, and RSS feed
  generator are built locally and tested. The catalog is empty and the site
  is not deployed from these local changes. Import a small, verified article
  pilot into the public catalog before syndication; the feed currently has no
  article items.
- List each managed property and confirm whether it can consume RSS. Start
  with excerpts and canonical links, not automatic full-text copying.
- The existing Buffer workspace still has three channels. A second workspace
  requires Ben's/operator's selected platforms, account connections, separate
  organization credentials, and an approved channel map. Facebook Page,
  YouTube Shorts, and LinkedIn remain candidates, not connected destinations.
- The candidate trio has distinct tradeoffs: Facebook Pages and LinkedIn
  Pages support automatic publishing through Buffer; connecting a LinkedIn
  Page requires Super Admin access. YouTube Shorts fits the existing vertical
  clips, but Buffer's current help page says its Free plan uses notification
  publishing (finish in the YouTube app); automatic publishing is on paid
  plans and currently has a temporary 10-Shorts-per-day limit. Buffer
  currently lists up to three channels on Free; Essentials is priced per
  channel (currently $6/month monthly or $5/month equivalent billed yearly
  for the first ten). Recheck plan limits and prices before connecting.
  Official references:
  [Buffer supported channels](https://support.buffer.com/articles/supported-channels-LM3P7Y4zsp),
  [YouTube Shorts](https://support.buffer.com/articles/using-youtube-shorts-with-buffer-Jl8iR6jIck),
  [LinkedIn](https://support.buffer.com/articles/using-linkedin-with-buffer-K7tRkGD3mH),
  and [pricing](https://buffer.com/pricing).
- GitHub run failures are visible in Actions and summaries. A dedicated email
  or messaging alert and "queued but never published" reconciliation still
  need a chosen notification destination and a supported read path for
  platform outcomes.

### Phase 2: Article Intake Pilot

Pilot the private Drive inbox with three representative Ben articles. Verify
that original files and hashes remain unchanged, generated packaging is
separate, existing citations are preserved, and the exception gate catches
material changes or uncertain additions without requiring review of every
routine field.

### Phase 3: Archive Import and RSS

Inventory the historical archive, resolve duplicates and dates, then publish
the verified collection in manageable batches. The excerpt-first article RSS
feed generator is ready, but the catalog is empty. Connect one confirmed
managed property as a feed consumer and verify the canonical links before
scaling out; do not copy full text by default.

### Phase 4: Canonical Site Publishing

Static article rendering now uses the existing `build.mjs` architecture.
Before the first public article, connect the private Drive intake and
publication workflow, preserve the source file/hash, and verify the generated
URL, metadata, structured data, sitemap entry, and mobile rendering.

### Phase 5: Ben-First Distribution

Begin with the currently connected three Buffer channels. Add the second
workspace's three channels after checking account ownership, platform support,
content fit, and costs. Release archive features and new articles on a
measured cadence. Reuse the approved podcast-cropping system for Ben-related
material, with accurate attribution and source links.

### Phase 6: Improve Discoverability

Strengthen the author page, internal links, citation links already present,
feeds, article metadata, and genuinely useful question/answer material. Use
Search Console and privacy-conscious, first-party campaign measurement.
Treat search and AI citations as outcomes to measure, never promises.

## Success Criteria

- Ben can submit an article without editing GitHub or the website.
- The stored original's hash remains unchanged through intake and publication.
- No AI-generated body text replaces or silently edits the original article.
- Routine additions that pass agreed checks can publish automatically;
  exceptional or claim-changing material is held for review.
- RSS consumers receive accurate metadata and canonical links, while the full
  historical archive remains available through the site and sitemap.
- Every selected destination has a truthful, auditable delivery state and
  published URL where available.
- The operator receives an actionable alert when the system is running but
  not producing verified reach.
- Reporting emphasizes attributable visits to Ben's properties, article
  readership, meaningful shares/saves, and qualified inquiries rather than
  raw post volume alone.

## Decisions to Confirm During the Pilot

- Which properties are actively managed for Ben and what each one is for
- Which verified bio, credentials, and author links may be published
- The three additional social channels and the accounts authorized to connect
- Whether the private Google Drive inbox is convenient for Ben
- Which narrow exceptions require review (for example, changed claims,
  uncertain dates, or unapproved images) while intact Ben-authored text can
  move through the agreed routine path
- Which calls to action belong on which article types and properties

import os
import sys
import argparse
import datetime
from src.config import config
from src.buffer_publisher import (
    get_buffer_profiles,
    get_channel_queue_count,
    can_schedule,
    dispatch_platform_post
)
from src.delivery_ledger import get_delivery_record, record_delivery

def log_progress(stage: str, message: str):
    """Outputs standardized log messages for CLI and Master Hub Web UI."""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [{stage.upper()}] {message}", flush=True)

def run_pipeline(
    mode: str = "all",
    max_items_per_source: int = 2,
    visual_style: str = "alternate",
    max_clips: int = 3,
) -> int:
    log_progress("init", f"Starting Pharmacist Ben Promotion Engine in '{mode}' mode (Visual Style: {visual_style})...")
    if mode == "dry-run":
        log_progress("dry_run", "Dry run selected; no content processing or Buffer calls were made.")
        return 0

    if not config.BUFFER_ACCESS_TOKEN or not config.BUFFER_ORGANIZATION_ID:
        log_progress("buffer_error", "Buffer API key and organization ID are required; refusing to process content.")
        return 2

    # Discover connected Buffer profiles and their platforms
    profiles = [] if config.BUFFER_PROFILE_IDS else get_buffer_profiles()
    profile_mapping = config.get_profile_mapping()
    
    # If no profile IDs in config, use discovered profile IDs
    target_profiles = config.BUFFER_PROFILE_IDS or [p["id"] for p in profiles]
    if not target_profiles:
        log_progress("buffer_error", "No Buffer channels are configured or discoverable.")
        return 2

    for profile_id in target_profiles:
        queue_count = get_channel_queue_count(profile_id)
        if queue_count is None:
            log_progress("buffer_error", f"Could not verify Buffer queue for channel {profile_id}; refusing to process content.")
            return 2

    if mode == "validate-only":
        log_progress(
            "buffer_validated",
            f"Read-only Buffer validation succeeded for {len(target_profiles)} channel(s); no content was processed or queued.",
        )
        return 0

    log_progress("buffer", f"Targeting {len(target_profiles)} configured Buffer channels.")

    from src.drive_sync import (
        fetch_unprocessed_files,
        download_file,
        upload_public_clip,
        load_manifest,
        save_manifest,
    )
    from src.gemini_processor import analyze_raw_media, generate_captions_for_existing_short
    from src.video_cutter import render_vertical_short
    from src.audiogram_generator import render_audiogram_motion_video
    from src.rss_ingest import (
        fetch_unprocessed_podcast_episodes,
        download_podcast_audio_sample,
        download_podcast_image,
    )
    from src.image_generator import generate_clip_topic_image
    from src.skool_generator import render_skool_quiz_embed
    from src.sheets_reporter import log_event

    manifest = load_manifest()
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
    style_counter = manifest.get("visual_style_counter", 0)
    pipeline_errors: list[str] = []
    work_items = 0
    dispatch_attempts = 0
    dispatch_successes = 0

    def dispatch_to_profile(
        source_type: str,
        source_id: str,
        unit_id: str,
        profile_id: str,
        platform_type: str,
        item_name: str,
        content_type: str,
        caption_tiktok: str,
        caption_instagram: str,
        post_x: str,
        media_url: str,
        destination_url: str,
    ) -> bool:
        nonlocal dispatch_attempts, dispatch_successes
        previous = get_delivery_record(manifest, source_type, source_id, unit_id, profile_id)
        if previous:
            if previous.get("status") == "queued":
                log_progress("buffer_skip", f"{platform_type} delivery for {item_name} was already queued.")
                return True
            pipeline_errors.append(
                f"{platform_type} delivery for {item_name} has an unresolved Buffer outcome; reconcile it before retrying."
            )
            return False

        queue_available = can_schedule(profile_id, limit=10)
        if queue_available is None:
            pipeline_errors.append(f"Could not verify Buffer queue for {platform_type} ({item_name}).")
            log_event(now_str, item_name, content_type, "Queue status unknown", "", destination_url)
            return False
        if not queue_available:
            pipeline_errors.append(f"Buffer queue is full for {platform_type} ({item_name}).")
            log_event(now_str, item_name, content_type, "Deferred: queue full", "", destination_url)
            return False

        dispatch_attempts += 1
        update = dispatch_platform_post(
            profile_id=profile_id,
            platform_hint=platform_type,
            caption_tiktok=caption_tiktok,
            caption_instagram=caption_instagram,
            post_x=post_x,
            media_url=media_url,
        )
        status = str(update.get("status", "failed")).lower()
        post_id = str(update.get("updates", [{}])[0].get("id", "")) if update.get("updates") else ""
        if update.get("success") is True and status == "queued" and post_id:
            record_delivery(manifest, source_type, source_id, unit_id, profile_id, "queued", post_id)
            save_manifest(manifest)
            dispatch_successes += 1
            log_event(now_str, item_name, content_type, "Queued", post_id, destination_url)
            return True

        if status in {"unknown", "draft"}:
            record_delivery(manifest, source_type, source_id, unit_id, profile_id, "unknown", post_id or None)
            save_manifest(manifest)
        errors = update.get("errors") or [update.get("error", f"Buffer returned status '{status}'.")]
        error_text = "; ".join(str(error) for error in errors if error)
        pipeline_errors.append(f"{platform_type} delivery failed for {item_name}: {error_text}")
        log_event(now_str, item_name, content_type, f"Delivery {status}", post_id, destination_url)
        log_progress("buffer_error", f"{platform_type} delivery failed for {item_name}: {error_text}")
        return False

    # ==========================================
    # TRACK 1: Existing Google Drive Shorts (<3m)
    # ==========================================
    if mode in ["all", "shorts"]:
        log_progress("drive", f"Scanning Google Drive shorts folder: '{config.GDRIVE_EXISTING_FOLDER_ID or 'Not Configured'}'")
        try:
            existing_files = fetch_unprocessed_files(config.GDRIVE_EXISTING_FOLDER_ID, "existing_shorts")
        except Exception as e:
            log_progress("drive_warn", f"Could not scan Drive folder (check credentials/folder ID): {e}")
            pipeline_errors.append(f"Could not scan the Google Drive shorts folder: {e}")
            existing_files = []

        files_to_process = existing_files[:max_items_per_source]
        work_items += len(files_to_process)
        log_progress("drive", f"Found {len(existing_files)} new unprocessed shorts in Google Drive.")

        for file in files_to_process:
            file_id = file["id"]
            file_name = file["name"]
            log_progress("process_short", f"Processing uploaded short: '{file_name}' ({file_id})")

            local_raw_path = f"tmp/raw_shorts/{file_name}"
            download_file(file_id, local_raw_path, item_meta=file)

            log_progress("gemini", f"Analyzing video with Gemini 2.5 Flash for hooks and platform copy...")
            captions = generate_captions_for_existing_short(local_raw_path)

            output_clip_path = f"output/shorts/{file_id}_burned.mp4"
            log_progress("ffmpeg", f"Rendering vertical 9:16 video with burned hook & CTA banner...")
            try:
                render_vertical_short(
                    input_video=local_raw_path,
                    start_time="00:00",
                    end_time="02:59",
                    hook_text=captions.hook_headline,
                    cta_text=captions.burned_cta_text or "Full Archive @ PharmacistBensAcademy.com",
                    output_path=output_clip_path
                )
            except Exception as e:
                log_progress("ffmpeg_warn", f"Video rendering encountered an error: {e}. Proceeding with source clip.")
                output_clip_path = local_raw_path

            # Upload newly branded, burned vertical short to GitHub Releases CDN
            try:
                media_url = upload_public_clip(output_clip_path, f"ben_short_{file_id}.mp4") or file.get("direct_url")
            except Exception as e:
                pipeline_errors.append(f"Could not host uploaded short '{file_name}': {e}")
                log_progress("hosting_error", f"Could not host uploaded short '{file_name}': {e}")
                continue
            log_progress("hosting", f"Direct video asset URL for Buffer (GitHub CDN): {media_url}")

            if not media_url:
                pipeline_errors.append(f"No public media URL is available for short '{file_name}'.")
                log_progress("hosting_error", f"No public media URL is available for short '{file_name}'.")
                continue

            # Queue once per channel and retain successful channel outcomes for retries.
            short_complete = bool(target_profiles)
            for pid in target_profiles:
                platform_type = profile_mapping.get(pid, "social")
                profile_complete = dispatch_to_profile(
                    "drive-short",
                    file_id,
                    "short",
                    pid,
                    platform_type,
                    file_name,
                    "Drive Short (Video)",
                    captions.caption_tiktok,
                    captions.caption_instagram,
                    captions.post_x,
                    media_url,
                    config.WEBSITE_URL,
                )
                short_complete = short_complete and profile_complete

            if short_complete:
                if file_id not in manifest["existing_shorts"]:
                    manifest["existing_shorts"].append(file_id)
                save_manifest(manifest)
                log_progress("short_done", f"Completed short '{file_name}'. Manifest updated.")
            else:
                log_progress("short_retry", f"Short '{file_name}' is incomplete and will retry unresolved channels next run.")

    # ==========================================
    # TRACK 2: Podcast RSS Feeds (The 3 Shows)
    # ==========================================
    if mode in ["all", "podcasts"]:
        log_progress("rss", "Checking podcast RSS feeds (Pharmacist Ben's Bytes, The Mineral Way, The Art of Aging Well)...")
        new_episodes = fetch_unprocessed_podcast_episodes(max_per_feed=3)
        episodes_to_process = new_episodes[:max_items_per_source]
        work_items += len(episodes_to_process)
        log_progress("rss", f"Found {len(new_episodes)} new podcast episodes across feeds.")

        for ep in episodes_to_process:
            safe_show = ep.podcast_name.lower().replace(" ", "_").replace("'", "")[:10]
            safe_id = "".join(c for c in ep.episode_id if c.isalnum())[-12:]
            log_progress("podcast_ep", f"Processing episode from '{ep.podcast_name}': {ep.title}")

            local_audio_path = f"tmp/audio/{safe_show}_{safe_id}.mp3"
            log_progress("audio_dl", f"Downloading audio sample from episode...")
            try:
                download_podcast_audio_sample(ep.audio_url, local_audio_path)
            except Exception as e:
                log_progress("audio_warn", f"Could not download audio stream: {e}. Skipping episode.")
                pipeline_errors.append(f"Could not download audio for '{ep.title}': {e}")
                continue

            log_progress("gemini", "Analyzing episode audio with Gemini for golden nuggets & Skool quiz...")
            try:
                analysis = analyze_raw_media(local_audio_path)
            except Exception as e:
                log_progress("gemini_warn", f"Gemini audio analysis failed: {e}")
                pipeline_errors.append(f"Gemini analysis failed for '{ep.title}': {e}")
                continue

            # 1. Generate Skool Community Quiz Embed
            quiz_path = f"output/quizzes/{safe_show}_{safe_id}_quiz.html"
            log_progress("quiz", f"Generating interactive Skool quiz embed at {quiz_path}...")
            render_skool_quiz_embed(
                question=analysis.quiz_question,
                options=analysis.quiz_options,
                correct_idx=analysis.quiz_correct_index,
                explanation=analysis.quiz_explanation,
                output_path=quiz_path
            )

            # 2. Render Vertical 9:16 Audiogram Motion Video with Alternating Visual Imagery
            local_show_image_path = f"tmp/images/{safe_show}_{safe_id}_show.jpg"
            chosen_show_image_path = None
            if ep.image_url:
                log_progress("image_dl", f"Downloading cover artwork for '{ep.title}'...")
                downloaded_img = download_podcast_image(ep.image_url, local_show_image_path)
                if downloaded_img and os.path.exists(downloaded_img):
                    chosen_show_image_path = downloaded_img

            if not chosen_show_image_path and os.path.exists("assets/pharmacist_ben.jpg"):
                chosen_show_image_path = "assets/pharmacist_ben.jpg"

            clips_to_process = analysis.clips[:max_clips]
            episode_complete = bool(clips_to_process) and bool(target_profiles)
            log_progress("clips_found", f"Extracted {len(clips_to_process)} golden nuggets from '{ep.title}'. Rendering audiograms...")
            if not clips_to_process:
                pipeline_errors.append(f"No clips were extracted from '{ep.title}'.")

            for idx, clip in enumerate(clips_to_process):
                unit_id = f"clip-{idx}"
                if target_profiles and all(
                    (get_delivery_record(manifest, "podcast", ep.episode_id, unit_id, pid) or {}).get("status") == "queued"
                    for pid in target_profiles
                ):
                    log_progress("buffer_skip", f"All channels already have clip {idx + 1} of '{ep.title}' queued.")
                    continue

                audiogram_path = f"output/audiograms/{safe_show}_{safe_id}_clip_{idx}.mp4"
                
                # Determine alternating visual style:
                # Even counter: Show artwork / brand portrait
                # Odd counter: Gemini-crafted topic illustration
                current_style_idx = style_counter + idx
                if visual_style == "show":
                    is_topic_style = False
                elif visual_style == "topic":
                    is_topic_style = True
                else:
                    is_topic_style = (current_style_idx % 2 == 1)

                if is_topic_style:
                    log_progress("image_ai", f"Generating Gemini topic visual for '{clip.hook_headline}' (Clip {idx+1}/{len(clips_to_process)})...")
                    topic_img_path = f"tmp/images/{safe_show}_{safe_id}_topic_{idx}.png"
                    chosen_image_path = generate_clip_topic_image(
                        prompt=clip.visual_concept_prompt or clip.hook_headline,
                        keywords=clip.topic_search_keywords or clip.hook_headline,
                        output_path=topic_img_path,
                        fallback_image=chosen_show_image_path
                    )
                    badge_label = f"PHARMACIST BEN | {ep.podcast_name}"
                    badge_color = "0x38bdf8"  # Cyan border & badge accent
                    style_label = "Gemini Topic Illustration"
                else:
                    log_progress("image_show", f"Using show artwork for '{ep.podcast_name}' (Clip {idx+1}/{len(clips_to_process)})...")
                    chosen_image_path = chosen_show_image_path
                    badge_label = f"PHARMACIST BEN | {ep.podcast_name}"
                    badge_color = "0x38bdf8"  # Electric cyan for show cover art
                    style_label = "Show Cover Artwork"

                log_progress("ffmpeg", f"Rendering 9:16 audiogram for '{clip.hook_headline}' ({style_label})...")
                try:
                    render_audiogram_motion_video(
                        audio_path=local_audio_path,
                        start_time=clip.start_time,
                        end_time=clip.end_time,
                        show_title=ep.podcast_name,
                        quote_hook=clip.hook_headline,
                        cta_text="Full Archive @ PharmacistBensAcademy.com",
                        output_path=audiogram_path,
                        image_path=chosen_image_path,
                        badge_label=badge_label,
                        badge_color=badge_color,
                        output_gif=False
                    )
                except Exception as e:
                    log_progress("ffmpeg_warn", f"Audiogram render failed: {e}")
                    pipeline_errors.append(f"Audiogram render failed for '{ep.title}' clip {idx + 1}: {e}")
                    episode_complete = False
                    continue

                # Upload to GitHub Releases CDN for public Buffer access
                log_progress("hosting", f"Publishing {style_label} audiogram to GitHub CDN...")
                try:
                    media_url = upload_public_clip(audiogram_path, f"audiogram_{safe_show}_{safe_id}_{idx}.mp4")
                except Exception as e:
                    log_progress("hosting_warn", f"Could not publish audiogram to GitHub CDN: {e}")
                    pipeline_errors.append(f"Could not host '{ep.title}' clip {idx + 1}: {e}")
                    media_url = None

                if not media_url:
                    pipeline_errors.append(f"No public media URL is available for '{ep.title}' clip {idx + 1}.")
                    episode_complete = False
                    continue

                # Dispatch to Buffer
                for pid in target_profiles:
                    platform_type = profile_mapping.get(pid, "social")
                    profile_complete = dispatch_to_profile(
                        "podcast",
                        ep.episode_id,
                        unit_id,
                        pid,
                        platform_type,
                        f"{ep.podcast_name}: {ep.title} [Clip {idx + 1}]",
                        f"Podcast Audiogram ({style_label})",
                        clip.caption_tiktok,
                        clip.caption_instagram,
                        clip.post_x,
                        media_url,
                        config.PODCASTS_URL,
                    )
                    episode_complete = episode_complete and profile_complete

            if episode_complete:
                if ep.episode_id not in manifest["podcast_episodes"]:
                    manifest["podcast_episodes"].append(ep.episode_id)
                style_counter += len(clips_to_process)
                manifest["visual_style_counter"] = style_counter
                save_manifest(manifest)
                log_progress("podcast_done", f"Finished episode '{ep.title}' ({len(clips_to_process)} clips processed). Manifest saved.")
            else:
                log_progress("podcast_retry", f"Episode '{ep.title}' will be retried on next run (audiogram not yet scheduled).")

    if pipeline_errors:
        log_progress(
            "summary",
            f"Queued {dispatch_successes} Buffer delivery(s) from {dispatch_attempts} attempt(s); "
            f"{len(pipeline_errors)} delivery/processing issue(s) remain.",
        )
        for error in pipeline_errors[:10]:
            log_progress("failure", error)
        return 1

    if work_items == 0:
        log_progress("idle", "No new eligible content was found.")
    else:
        log_progress("complete", f"Queued {dispatch_successes} new Buffer delivery(s).")
    return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pharmacist Ben Promotion Engine Orchestrator")
    parser.add_argument(
        "--mode",
        choices=["all", "shorts", "podcasts", "dry-run", "validate-only"],
        default="all",
        help="Execution mode",
    )
    parser.add_argument("--max", type=int, default=2, help="Max items per source to process")
    parser.add_argument("--max-clips", type=int, default=3, help="Max clips to extract per podcast episode")
    parser.add_argument(
        "--style",
        choices=["topic", "alternate", "show"],
        default="topic",
        help="Visual imagery style for audiograms: 'topic' (content-relevant original image for each post, default), 'alternate' (alternates show art & topic art), 'show' (always show art)"
    )
    args = parser.parse_args()

    sys.exit(
        run_pipeline(
            mode=args.mode,
            max_items_per_source=args.max,
            visual_style=args.style,
            max_clips=args.max_clips,
        )
    )

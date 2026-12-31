import os
import sys
import json
import shutil
import subprocess
from src.config import config

def run_buffer_cli(subcommand: list[str], input_str: str | None = None, timeout: int = 30) -> tuple[int, str, str]:
    """
    Executes a Buffer CLI subcommand with robust cross-platform compatibility.
    Handles Linux/POSIX (shell=False) vs Windows (.cmd batch wrappers).
    """
    token = config.BUFFER_ACCESS_TOKEN
    env = os.environ.copy()
    if token:
        env["BUFFER_API_KEY"] = token
        env["BUFFER_ACCESS_TOKEN"] = token

    # Check if 'buffer' CLI is installed globally or in PATH
    buffer_bin = shutil.which("buffer")
    if buffer_bin:
        cmd = [buffer_bin] + subcommand
    else:
        npx_bin = shutil.which("npx") or "npx"
        cmd = [npx_bin, "--yes", "@bufferapp/cli"] + subcommand

    is_win = sys.platform.startswith("win")
    try:
        if is_win:
            res = subprocess.run(
                cmd,
                input=input_str,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=timeout,
                shell=True,
            )
        else:
            res = subprocess.run(
                cmd,
                input=input_str,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=timeout,
                shell=False,
            )
        return res.returncode, res.stdout, res.stderr
    except subprocess.TimeoutExpired as e:
        stdout = e.stdout.decode("utf-8", errors="replace") if isinstance(e.stdout, bytes) else e.stdout or ""
        return 124, stdout, "Buffer CLI timed out; delivery outcome may be unknown."
    except Exception as e:
        return 1, "", str(e)

def _safe_cli_error(value: str) -> str:
    message = (value or "").strip()
    token = config.BUFFER_ACCESS_TOKEN
    if token:
        message = message.replace(token, "[REDACTED]")
    return message[:500] or "Buffer CLI returned no error details."

def get_buffer_profiles() -> list[dict]:
    """
    Fetches connected social profiles from the configured Buffer organization.
    """
    if not config.BUFFER_ACCESS_TOKEN or not config.BUFFER_ORGANIZATION_ID:
        return []

    retcode, stdout, stderr = run_buffer_cli(["channels", "list", "--output", "json"], timeout=15)
    if retcode != 0 or not stdout.strip():
        print(f"Error fetching Buffer channels through CLI: {_safe_cli_error(stderr or stdout)}")
        return []

    try:
        response = json.loads(stdout)
        if isinstance(response, list):
            channels = response
        elif isinstance(response, dict):
            channels = response.get("channels", response.get("items", []))
        else:
            raise ValueError("Buffer CLI channel response was not an object or list.")
        if not isinstance(channels, list):
            raise ValueError("Buffer CLI channel response was not a list.")
        return [
            {
                "id": channel.get("id"),
                "service": channel.get("service"),
                "formatted_username": channel.get("name") or channel.get("formattedUsername"),
            }
            for channel in channels
            if isinstance(channel, dict) and channel.get("id")
        ]
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        print(f"Error parsing Buffer channel response: {e}")
        return []

def get_channel_queue_count(profile_id: str) -> int | None:
    """Returns the pending queue count, or None when Buffer cannot be queried."""
    org_id = config.BUFFER_ORGANIZATION_ID
    if not config.BUFFER_ACCESS_TOKEN or not org_id:
        return None

    retcode, stdout, stderr = run_buffer_cli([
        "posts", "list", "--organization-id", org_id,
        "--fields", "items.id,items.channel.id,items.status", "--output", "json"
    ], timeout=15)
    if retcode != 0 or not stdout.strip():
        print(f"Error checking Buffer queue: {_safe_cli_error(stderr or stdout)}")
        return None

    try:
        data = json.loads(stdout)
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            items = data.get("items")
        else:
            raise ValueError("Buffer CLI queue response was not an object or list.")
        if not isinstance(items, list):
            raise ValueError("Buffer CLI queue response did not include an items list.")
        channel_posts = []
        for post in items:
            if not isinstance(post, dict):
                continue
            channel = post.get("channel")
            channel_id = channel.get("id") if isinstance(channel, dict) else post.get("channelId")
            status = str(post.get("status", "")).lower()
            if channel_id == profile_id and status in {"scheduled", "sending"}:
                channel_posts.append(post)
        return len(channel_posts)
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        print(f"Error parsing Buffer queue response: {e}")
        return None

def can_schedule(profile_id: str, limit: int = 10) -> bool | None:
    """Checks the queue cap; None means queue status could not be verified."""
    count = get_channel_queue_count(profile_id)
    if count is None:
        return None
    return count < limit

def schedule_via_buffer_cli(
    channel_id: str,
    text: str,
    media_url: str | None = None,
    platform_hint: str = "social",
) -> dict:
    """Queues one post through the modern Buffer CLI without draft fallback."""
    if not config.BUFFER_ACCESS_TOKEN:
        return {"success": False, "status": "unconfigured", "error": "Buffer API key is missing."}
    if not config.BUFFER_ORGANIZATION_ID:
        return {
            "success": False,
            "status": "unconfigured",
            "error": "Buffer organization ID is missing.",
        }
    
    post_input = {
        "channelId": channel_id,
        "schedulingType": "automatic",
        "mode": "addToQueue",
        "text": text
    }
    
    # Attach video asset if available
    if media_url:
        post_input["assets"] = [{"video": {"url": media_url}}]

    plat = platform_hint.lower()
    if "instagram" in plat:
        post_input["metadata"] = {
            "instagram": {
                "type": "reel",
                "shouldShareToFeed": True
            }
        }
    elif "tiktok" in plat:
        post_input["metadata"] = {
            "tiktok": {
                "isAiGenerated": False
            }
        }

    retcode, stdout, stderr = run_buffer_cli(
        ["posts", "create", "--input", "-", "--output", "json"],
        input_str=json.dumps(post_input),
        timeout=30,
    )
    if retcode == 124:
        return {"success": False, "status": "unknown", "error": _safe_cli_error(stderr)}
    if retcode != 0:
        return {
            "success": False,
            "status": "failed",
            "error": _safe_cli_error(stderr or stdout),
        }
    if not stdout.strip():
        return {
            "success": False,
            "status": "unknown",
            "error": "Buffer CLI returned no post response.",
        }

    try:
        raw = json.loads(stdout)
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "status": "unknown",
            "error": f"Buffer CLI returned invalid JSON: {e}",
        }

    if isinstance(raw, dict) and raw.get("errors"):
        return {
            "success": False,
            "status": "failed",
            "error": _safe_cli_error(json.dumps(raw["errors"])),
        }
    post = raw.get("post", raw) if isinstance(raw, dict) else {}
    post_id = post.get("id") if isinstance(post, dict) else None
    post_status = str(post.get("status", "")).lower() if isinstance(post, dict) else ""
    if post_status in {"draft", "failed", "error"}:
        return {
            "success": False,
            "status": post_status,
            "post_id": post_id,
            "error": f"Buffer returned post status '{post_status}', not queued.",
        }
    if not post_id:
        return {
            "success": False,
            "status": "unknown",
            "error": "Buffer CLI response did not include a post ID.",
        }
    return {"success": True, "status": "queued", "post_id": str(post_id)}

def schedule_buffer_post(
    profile_ids: list[str],
    text: str,
    media_url: str | None = None,
    platform_hint: str = "social"
) -> dict:
    """
    Queues an update to each Buffer channel through the modern CLI.
    """
    if not profile_ids:
        return {
            "success": False,
            "status": "unconfigured",
            "updates": [],
            "errors": ["No Buffer channels were configured."],
        }

    results = [
        schedule_via_buffer_cli(profile_id, text, media_url, platform_hint)
        for profile_id in profile_ids
    ]
    successful = [result for result in results if result.get("success")]
    failed = [result for result in results if not result.get("success")]
    if not failed:
        status = "queued"
    elif successful:
        status = "partial"
    elif any(result.get("status") == "unknown" for result in failed):
        status = "unknown"
    else:
        status = failed[0].get("status", "failed")
    return {
        "success": len(successful) == len(results),
        "status": status,
        "updates": [
            {"id": result["post_id"], "status": "queued"}
            for result in successful
        ],
        "errors": [
            result.get("error", result.get("status", "Buffer request failed"))
            for result in failed
        ],
    }

def dispatch_platform_post(
    profile_id: str,
    platform_hint: str,
    caption_tiktok: str,
    caption_instagram: str,
    post_x: str,
    media_url: str | None = None
) -> dict:
    """
    Selects the right copy for the specific platform type and dispatches to Buffer.
    """
    platform = platform_hint.lower()
    if "tiktok" in platform:
        copy_text = caption_tiktok
    elif "instagram" in platform or "insta" in platform:
        copy_text = caption_instagram
    elif "x" in platform or "twitter" in platform:
        copy_text = post_x
    else:
        copy_text = caption_instagram  # Default balanced fallback

    return schedule_buffer_post([profile_id], text=copy_text, media_url=media_url, platform_hint=platform_hint)

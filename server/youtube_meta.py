# server/youtube_meta.py

from datetime import datetime
import textwrap

def _clean(s, maxlen=None):
    s = (s or "").strip()
    if maxlen:
        return s[:maxlen]
    return s

def build_professional_youtube_metadata(
    topic,
    script,
    channel_name="",
    upload_type="short",            # "short" or "long"
    language="en",
    social_links=None,              # dict: {"instagram": "...", "twitter": "...", "tiktok": "..."}
    sponsor_text=None,              # sponsor/affiliate disclosure if any
    credits=None,                   # list of credit strings
    extra_tags=None,                # list of additional tags
    include_full_script_in_desc=False
):
    """
    Returns a dict with fields ready to send to YouTube API:
      {
        "title": str,
        "title_variants": [str, ...],
        "description": str,
        "tags": [str,...],
        "hashtags": str,            # put at end of description
        "thumbnail_text": str,
        "auto_comment": str,
        "privacyStatus": "public/private/unlisted",
        "publishAt": None or "YYYY-MM-DDTHH:MM:SSZ"
      }

    Usage: call this, then feed the returned fields into your uploader.
    """

    # Normalize inputs
    topic = _clean(topic)
    script = _clean(script)
    channel_name = _clean(channel_name)
    social_links = social_links or {}
    credits = credits or []
    extra_tags = extra_tags or []

    now = datetime.utcnow().strftime("%Y-%m-%d")
    short_flag = upload_type == "short"

    # ---------- TITLE ----------
    # Primary title: concise + curiosity + brackets for context
    bracket = "【Short Story】" if short_flag else "【Story】"
    primary_title = _clean(f"{topic} {bracket} | What Happens Next Will Shock You", maxlen=95)

    # Title variants for A/B testing (shorter / emotional / keyword-first)
    title_variants = [
        primary_title,
        _clean(f"{topic} — Don’t Watch Alone", maxlen=95),
        _clean(f"{topic} | A True Short Story", maxlen=95),
        _clean(f"{topic} (You Won’t Believe The Twist)", maxlen=95)
    ]

    # ---------- DESCRIPTION ----------
    # Hook (first 2 lines must be a strong hook for CTR)
    hook = _clean(script.replace("\n", " ")[:220])  # short hook from script
    if not hook:
        hook = f"A gripping short story: {topic} — watch till the end for a twist."

    # TL;DR line — SEO friendly
    tldr = f"TL;DR: {topic} — a { 'short' if short_flag else 'full-length' } suspense story with an unexpected twist."

    # Production / credits block
    credits_block = ""
    if credits:
        credits_block = "Production & Credits:\n" + "\n".join(f"- {c}" for c in credits) + "\n\n"

    # Social links block
    social_block_lines = []
    for k, v in social_links.items():
        if v:
            social_block_lines.append(f"{k.title()}: {v}")
    social_block = ""
    if social_block_lines:
        social_block = "Connect with us:\n" + "\n".join(f"• {l}" for l in social_block_lines) + "\n\n"

    # Sponsor/disclosure block
    sponsor_block = ""
    if sponsor_text:
        sponsor_block = f"Sponsored / Affiliate Disclosure:\n{sponsor_text}\n\n"

    # Full script or preview insertion
    if include_full_script_in_desc:
        script_block = "Full Script:\n" + script + "\n\n"
    else:
        # keep first 450 chars for preview + CTA leading to watch full (if longform host)
        preview = script[:450]
        script_block = f"{preview}...\n\n"

    # Resource links placeholders (edit these with real links in your upload pipeline)
    resources_block = (
        "Resources & Links:\n"
        "• Full video page / playlist: <PLAYLIST_OR_VIDEO_URL>\n"
        "• Submit ideas / contact: mail@example.com\n"
        "• Use this template: <TEMPLATE_LINK>\n\n"
    )

    # Copyright & disclaimer (important for takedown/responsibility)
    copyright_block = (
        f"© {now.split('-')[0]} {channel_name or 'Creator'}. All rights reserved.\n"
        "This video uses AI-assisted content creation tools. Clips, music, and assets are used under license or fair use.\n\n"
    )

    # Call-to-action section (strong & specific)
    cta_block = (
        "Like this story? 👍  Subscribe & hit the bell to see new shorts every day.\n"
        "Comment your theory below — I reply to the best ones. 👇\n"
        "Share this with a friend who loves mysteries. 🔁\n\n"
    )

    # Hashtags — large block (40+ safe tags). Put at end of description.
    hashtags = (
        "#shorts #youtubeshorts #shortsvideo #shortsfeed #shortsyoutube "
        "#viral #trending #fyp #reels #explore #explorepage "
        "#story #storytime #mystery #suspense #thriller #creepy #horror "
        "#ai #aistory #cinematic #2025 #amazing #mustwatch "
        "#viralvideo #videotrending #dailyshorts #newvideo #wow "
        "#digitalart #aivideo #aitools #creative #inspiration "
        "#mindblowing #unexpected #twist #shock #scary #mustsee "
    )

    # Combine description pieces in an upload-ready layout
    description_parts = [
        hook,
        "",
        tldr,
        "",
        script_block,
        credits_block,
        resources_block,
        social_block,
        sponsor_block,
        cta_block,
        copyright_block,
        "——\nTips: Watch all the way to the end for the twist.",
        "",
        "Hashtags:", hashtags
    ]
    description = "\n".join(p for p in description_parts if p)

    # ---------- TAGS ----------
    # Core tags + extras
    base_tags = [
        "shorts", "youtubeshorts", "viral", "trending", "story",
        "storytime", "ai", "aistory", "cinematic", "mystery",
        "suspense", "thriller", "creepy", "scaryshorts",
        "2025", "explorepage", "viralvideo", "new", "dailyshorts"
    ]
    tags = list(dict.fromkeys(base_tags + extra_tags))  # remove duplicates, keep order

    # ---------- THUMBNAIL TEXT SUGGESTION ----------
    # Short, punchy thumbnail overlay text (fits a short thumbnail)
    thumb_text = f"{topic}\n(Wait for the twist)" if len(topic) <= 30 else f"{topic[:30]}...\n(Watch till end)"

    # ---------- AUTO-COMMENT (for immediate engagement) ----------
    auto_comment = (
        "👀 Did you spot the clue? Comment below — best comment pinned! 🔔\n"
        "If you want more like this, reply with 'more twists'."
    )

    # ---------- UPLOAD CONTROLS ----------
    privacyStatus = "public"   # default; your uploader can override
    publishAt = None           # None = publish now; or use "YYYY-MM-DDTHH:MM:SSZ" to schedule

    # Return a ready-to-use dict
    return {
        "title": primary_title,
        "title_variants": title_variants,
        "description": description,
        "tags": tags,
        "hashtags": hashtags,
        "thumbnail_text": thumb_text,
        "auto_comment": auto_comment,
        "privacyStatus": privacyStatus,
        "publishAt": publishAt,
        "metadata_generated_at": datetime.utcnow().isoformat() + "Z"
    }

# -------------------------
# Example usage (remove or adapt in production)
# -------------------------
if __name__ == "__main__":
    sample_topic = "The Call From Tomorrow"
    sample_script = (
        "At 11:59 PM, Rahul gets a call from his own number... The voice on the other end says, "
        "'Don't open the door at midnight.' He laughs it off — but something knocks at 12:00."
    )
    meta = build_professional_youtube_metadata(
        topic=sample_topic,
        script=sample_script,
        channel_name="justindianthings",
        upload_type="short",
        social_links={"instagram": "https://instagram.com/justindianthings", "twitter": "https://twitter.com/jit"},
        sponsor_text="No sponsor for this video.",
        credits=["Written & produced by: Bikram", "Voice: AI Voice Engine", "Music: Royalty-Free Pack"],
        extra_tags=["indian shorts", "hindi story"]
    )
    import json
    print(json.dumps(meta, indent=2, ensure_ascii=False))

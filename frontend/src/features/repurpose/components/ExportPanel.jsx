"use client";

import { useState } from "react";
import { Card, SectionTitle, buttonClass } from "@/components/ui";
import { useAsync } from "@/shared/hooks/useAsync";
import { errorMessage } from "@/shared/utils/format";
import { clipMediaUrl, oauthStart, publish, publishAccounts, recordExport } from "../services/repurposeApi";
import { AspectRatioSelector } from "./AspectRatioSelector";
import { CaptionStylePicker } from "./CaptionStylePicker";

/** Download the rendered clips, or publish them to YouTube Shorts / Instagram Reels. */
export function ExportPanel({ project, jobId, selected }) {
  const [message, setMessage] = useState(null);
  const accounts = useAsync(publishAccounts, { immediate: true, args: [] });
  const chosen = project.clips.filter((c) => selected.includes(c.id));

  async function downloadAll() {
    setMessage(null);
    try {
      await recordExport({ project_id: project.id, clip_ids: selected });
      chosen.forEach((c) => {
        const a = document.createElement("a");
        a.href = clipMediaUrl(jobId, c.id, "download");
        a.download = `${c.id}.mp4`;
        a.click();
      });
    } catch (err) {
      setMessage(errorMessage(err));
    }
  }

  async function connect(provider) {
    try {
      const { url } = await oauthStart(provider);
      if (url && url !== "#") window.location.assign(url);
    } catch (err) {
      setMessage(errorMessage(err));
    }
  }

  async function post(account) {
    setMessage(null);
    try {
      for (const clip of chosen) {
        await publish({
          platform: account.provider === "youtube" ? "youtube_shorts" : account.provider,
          account_id: account.id,
          job_id: jobId,
          clip_id: clip.id,
          title: clip.title,
          description: clip.hook ?? "",
          tags: (clip.hashtags ?? []).map((h) => h.replace(/^#/, "")),
        });
      }
      setMessage(`Queued ${chosen.length} clip${chosen.length === 1 ? "" : "s"} for ${account.display_name ?? account.provider}.`);
    } catch (err) {
      setMessage(errorMessage(err));
    }
  }

  const linked = accounts.data ?? [];
  return (
    <Card className="flex flex-col gap-5">
      <SectionTitle>Export</SectionTitle>
      <p className="text-sm text-muted">
        Clips are rendered as 1080x1920 MP4 with burned-in captions while the job runs. Format and caption style are
        set on the server.
      </p>
      <AspectRatioSelector value={project.aspect_ratio ?? "9:16"} disabled />
      <CaptionStylePicker value="bold" disabled />
      <div>
        <button type="button" disabled={!chosen.length} onClick={downloadAll} className={buttonClass("primary", "lg")}>
          Download {chosen.length} clip{chosen.length === 1 ? "" : "s"}
        </button>
      </div>
      <div className="flex flex-col gap-2">
        <span className="text-sm font-semibold">Publish selected</span>
        <div className="flex flex-wrap gap-2">
          {linked.map((a) => (
            <button key={a.id} type="button" disabled={!chosen.length} onClick={() => post(a)} className={buttonClass("secondary")}>
              Post to {a.display_name ?? a.provider}
            </button>
          ))}
          {!linked.some((a) => a.provider === "youtube") && (
            <button type="button" onClick={() => connect("youtube")} className={buttonClass("ghost")}>
              Connect YouTube
            </button>
          )}
          {!linked.some((a) => a.provider === "instagram") && (
            <button type="button" onClick={() => connect("instagram")} className={buttonClass("ghost")}>
              Connect Instagram
            </button>
          )}
        </div>
        <p className="text-[13px] text-muted">TikTok: download the MP4 and upload it in the app.</p>
      </div>
      {message && <p className="text-sm font-semibold">{message}</p>}
    </Card>
  );
}

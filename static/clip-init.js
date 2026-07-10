const CLIP_TTS =
  window.location.port === "8790" ? "/api/tts" : "/api/tts";
const CLIP_API =
  window.location.port === "8790" ? "/api/clips" : "/api/clips";
const CLIP_RSS =
  window.location.port === "8790"
    ? "/api/podcast/feed.rss"
    : "/api/podcast/feed.rss";

if (typeof ClipStudio !== "undefined") {
  ClipStudio.init({
    appId: "v8-supercars-dazza",
    appName: "V8 Supercars · DAZZA",
    shareTitle: "DAZZA — V8 Supercars Bogan Commentary",
    hashtags: "🏎️ #Supercars #V8 #DAZZA #Townsville500 #Repco",
    defaultAnnouncer: "dazza",
    defaultAnnouncerName: "Dazza McCrackin",
    ttsUrl: CLIP_TTS,
    clipsApiUrl: CLIP_API,
    podcastFeedUrl: CLIP_RSS,
    eventTitleSelector: "#hero-title",
    filePrefix: "dazza-v8",
    librarySelector: "#clip-library",
    ttsLocale: "en-au",
  });
}

function dazzaClipLine(text, label) {
  return ClipStudio.makeLine(
    text,
    "Dazza McCrackin",
    "dazza",
    { ttsLocale: "en-au", event_label: label || "DAZZA" }
  );
}

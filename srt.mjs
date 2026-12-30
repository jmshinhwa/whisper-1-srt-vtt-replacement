// What response_format: "srt" did in whisper-1, without whisper-1. Node 18 or later, no packages.
//   APIFY_TOKEN=... node srt.mjs https://example.com/episode.mp3 srt
export async function transcribe(url, format = 'srt', language = 'auto') {
    const answer = await fetch('https://api.apify.com/v2/acts/rulestamp~speech-to-text-audio-video/run-sync'
        + `?outputRecordKey=transcript-1.${format}`, {
        method: 'POST',
        headers: { authorization: `Bearer ${process.env.APIFY_TOKEN}`, 'content-type': 'application/json' },
        body: JSON.stringify({ urls: [url], language }),
    });
    const text = await answer.text();
    if (!answer.ok) throw new Error(`No ${format} came back (${answer.status}): ${text.slice(0, 300)}`);
    if (!text.trim()) throw new Error(`No ${format} came back: the link could not be opened, or nobody speaks in the recording.`);
    return text;
}

if (process.argv[2]) console.log(await transcribe(process.argv[2], process.argv[3] ?? 'srt'));

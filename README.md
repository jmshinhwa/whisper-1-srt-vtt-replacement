# whisper-1 shuts down on February 26, 2027. Keep your SRT and VTT files.

If your code or workflow asks OpenAI for `response_format="srt"`, it stops on **February 26, 2027**. The model OpenAI recommends for recorded files, `gpt-transcribe`, answers in `json` only: no `srt`, no `vtt`, no `verbose_json`, so no time stamps either.

This repository has a replacement that is one HTTP call: a recording goes in, a finished SRT or VTT file comes out. It uses the open Whisper large-v3-turbo model through [Rulestamp Speech to Text](https://apify.com/rulestamp/speech-to-text-audio-video?utm_source=github&utm_medium=repo&utm_campaign=whisper1) (`rulestamp/speech-to-text-audio-video`) on Apify. We make that tool. Where something else suits you better, it says so [below](#when-something-else-is-better).

```bash
curl -X POST \
  "https://api.apify.com/v2/acts/rulestamp~speech-to-text-audio-video/run-sync?outputRecordKey=transcript-1.srt" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://example.com/episode.mp3"]}'
```

The answer is the SRT itself. `transcript-1.vtt` gives VTT, `transcript-1.md` gives text with the time in front of every paragraph.

## What OpenAI switches off

Read in OpenAI's documentation on December 30, 2026: [deprecations](https://developers.openai.com/api/docs/deprecations#2026-08-26-transcription-models), [file transcription guide](https://developers.openai.com/api/docs/guides/speech-to-text), [pricing](https://developers.openai.com/api/docs/pricing).

| | `whisper-1` | `gpt-transcribe` | this |
|---|---|---|---|
| Works after February 26, 2027 | no | yes | yes |
| SRT and VTT | yes | no | yes |
| Start and end times | segment and word | no | segment |
| Who is speaking | no | no | yes, on request |
| Largest file | 25 MB | 25 MB | 300 MB, 4 hours |
| Price per minute | $0.006 | $0.0045 | $0.0025 per minute of speech, plus $0.001 per call. With speakers $0.005, plus $0.002 per call |

`gpt-4o-transcribe`, `gpt-4o-mini-transcribe`, `gpt-4o-transcribe-diarize` and the `/v1/audio/translations` endpoint end on the same day.

## `gpt-4o-transcribe-diarize` ends too: who said what

It is the one model for which OpenAI's guide shows speaker labels. It shuts down on the same February 26, 2027, and the models OpenAI names in its place are `gpt-transcribe` and `gpt-live-transcribe`. In the guide, the example for speaker labels still uses the old model (read on December 30, 2026).

Here it is one more word in the same call:

```bash
curl -X POST \
  "https://api.apify.com/v2/acts/rulestamp~speech-to-text-audio-video/run-sync?outputRecordKey=transcript-1.srt" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://example.com/interview.mp3"],"speakers":true}'
```

```
16
00:01:02,710 --> 00:01:04,830
[Speaker 1] Welcome, John, to Gravity Assist.

17
00:01:05,610 --> 00:01:06,530
[Speaker 2] Thank you, Jim.
```

In the VTT every caption carries the standard voice tag, `<v Speaker 1>`. For JSON with `speaker`, `startSec`, `endSec` and `text`, call `run-sync-get-dataset-items` instead of `run-sync` and read `segments`.

- **Price:** $0.005 per minute of speech in all, plus $0.002 per call.
- **How long:** this 28-minute interview was back in 127 seconds. Above about 45 minutes, start it with `/runs`, because one call waits five minutes at most.
- **How right:** on five recordings with known speakers, 33 minutes, 96 to 99 of 100 words went to the right person. Up to eight voices.
- **What the old model could and this cannot:** it matched voices with samples you sent and used the real names. Here they are Speaker 1, Speaker 2 and so on.
- **Where it slips:** a voice over music can count as a second person, and where two talk at once it names one.

## Am I affected?

```bash
grep -rnE "whisper-1|gpt-4o(-mini)?-transcribe|audio/translations" . --exclude-dir=node_modules --exclude-dir=.git
```

For every other OpenAI model that ends, with file, line and date: [openai-model-retirement-check](https://github.com/jmshinhwa/openai-model-retirement-check), also ours.

**n8n:** the transcribe action of the OpenAI node had `const model = 'whisper-1'` written into it when we looked on December 30, 2026 ([source](https://github.com/n8n-io/n8n/blob/master/packages/%40n8n/nodes-langchain/nodes/vendors/OpenAi/v2/actions/audio/transcribe.operation.ts)). You do not see the model in the node, so a search for the name in your workflows finds nothing. Look for the node.

## Python

[`srt.py`](srt.py) needs only `requests`. It takes a link or a file on your computer. A local file goes into your own Apify storage and is deleted from there afterwards.

```python
from srt import transcribe

srt = transcribe("interview.mp3")                       # a 34.8 MB file took 32 seconds on December 30, 2026
vtt = transcribe("https://example.com/talk.mp4", "vtt")
```

Before:

```python
srt = client.audio.transcriptions.create(model="whisper-1", file=open("interview.mp3", "rb"), response_format="srt")
```

## Node

[`srt.mjs`](srt.mjs), Node 18 or later, no packages.

```js
import { transcribe } from './srt.mjs';
const vtt = await transcribe('https://example.com/talk.mp4', 'vtt');
```

## n8n

Import [`n8n/whisper-1-to-srt.json`](n8n/whisper-1-to-srt.json). In the node "SRT from the link" create a Header Auth credential: name `Authorization`, value `Bearer` and your Apify token. The file arrives as binary data in the field `srt`. Run in n8n 2.8.4 on December 30, 2026.

## What the captions look like

```
4
00:00:18,160 --> 00:00:24,820
in 1943 as part of the segregated
West Area computing unit.
```

Two lines of at most 42 characters, seven seconds at most, broken where a sentence or a clause ends.

How right the words are: NASA publishes its own captions for two films we ran, 564 words together. Ours differed in 28. Most were spellings such as "Feb 15" and "February 15th", or names on a title card that nobody says. About nine were really wrong or missing; four of them were one name, "Vaughn" for "Vaughan". Read the names before you publish.

## When something else is better

- **You need the text only, no times.** Change the model to `gpt-transcribe` and stay with OpenAI. That is the smallest step.
- **You need the speakers by their names.** You get Speaker 1 and Speaker 2, not Anna and Ben.
- **You need a time for every single word** in your own code. You get times per segment here.
- **You need an English translation.** `/v1/audio/translations` has no counterpart here; you get the language that is spoken.
- **The recording must not leave your computer.** Run [Whisper](https://github.com/openai/whisper) yourself. It is open source and writes SRT and VTT. Here the audio goes to Apify and to Cloudflare Workers AI.
- **It is live audio.** This is for recordings.

## Good to know

- One call waits up to five minutes. Our 24-minute file needed about half a minute. For very long recordings start the run with `/runs` instead of `/run-sync` and fetch the files when it is done.
- Apify's free plan comes with $5 of credit each month, about 33 hours of speech here.
- A link that cannot be opened, or a recording in which nobody speaks, costs only the $0.001 for the call. The scripts tell you, they do not return an empty file.
- Ready-made versions of the same task: [replace whisper-1](https://apify.com/rulestamp/speech-to-text-audio-video/examples/replace-whisper-1-srt-vtt) · [files over 25 MB](https://apify.com/rulestamp/speech-to-text-audio-video/examples/transcribe-audio-files-over-25-mb) · [MP4 to SRT](https://apify.com/rulestamp/speech-to-text-audio-video/examples/mp4-video-to-srt-subtitles) · [podcast feeds, new episodes only](https://apify.com/rulestamp/speech-to-text-audio-video/examples/transcribe-podcast-rss-feed)

MIT license for the scripts. If OpenAI moves the date or adds captions to `gpt-transcribe`, open an issue and we change this page.

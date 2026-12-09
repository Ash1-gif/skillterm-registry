---
name: ffmpeg
description: |
  FFmpeg universal media converter: transcode, cut, trim, convert, resize,
  compress and remux video and audio files. It can extract audio, strip
  streams, change frame rate, sample rate or channels, set metadata, apply
  video and audio filters, grab frames or thumbnails, make GIFs and
  stream-copy without re-encoding. Use when the user wants to convert mp4,
  mkv, mov, webm, mp3, wav, aac, flac or gif, change a codec (h264, h265,
  vp9, aac, opus), reduce file size or bitrate, cut a clip by timestamp,
  mute a video, rip audio, scale to 720p or 1080p, or list available
  codecs, formats and filters. Triggers on: ffmpeg, transcode, convert
  video, convert audio, extract audio, trim video, cut clip, remux, change
  container, compress video, resize video, video to gif, -c copy, -vf, -af.
metadata:
  version: "1.0.0"
  tool-version: "7.0.2"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[global opts] [[input opts] -i input]... {[output opts] output}..."
  tags:
    - media
    - video
    - audio
    - transcoding
---

# ffmpeg

FFmpeg is a command-line "universal media converter". It reads one or more inputs (files, devices, streams), optionally decodes, filters and re-encodes them, and writes one or more outputs in almost any container and codec.

## Overview

```
ffmpeg [options] [[infile options] -i infile]... {[outfile options] outfile}...
```

The most important rule is that **options apply to the next file named on the command line**:

- Options placed **before `-i`** apply to that input.
- Options placed **before an output filename** apply to that output.
- Global options (`-y`, `-n`, `-v`, `-stats`) can go first.
- An option placed after the last output filename is ignored (FFmpeg warns about it).

```bash
#      global  input-opts   input        output-opts             output
ffmpeg -y      -ss 30       -i in.mp4    -t 10 -c:v libx264      out.mp4
```

Key concepts:
- **Container vs codec**: `.mp4`, `.mkv` and `.webm` are containers. `h264`, `aac` and `vp9` are codecs inside them. FFmpeg picks the container from the output extension, or from `-f <fmt>`.
- **Streams**: a file holds video (`v`), audio (`a`) and subtitle (`s`) streams. Per-stream options take a `:<stream_spec>` suffix, such as `-c:v`, `-c:a`, `-b:v` or `-c:a:1`. The second audio stream is index `1` because indexes start at 0.
- **Stream copy**: `-c copy` remuxes without re-encoding. It is fast and lossless, but **filters cannot be applied** to copied streams.

## Installation

```bash
# Debian/Ubuntu
sudo apt install ffmpeg
# macOS
brew install ffmpeg
# Static Linux builds (the documented 7.0.2-static build): https://johnvansickle.com/ffmpeg/
#   download, extract, and put the ffmpeg binary on PATH
ffmpeg -version
```

## Getting Help and Capabilities

```bash
ffmpeg -h                      # basic options
ffmpeg -h long                 # more options (e.g. -map, -frames)
ffmpeg -h full                 # everything, very long
ffmpeg -h encoder=libx264      # options for one encoder (crf, preset, ...)
ffmpeg -h decoder=h264
ffmpeg -h muxer=mp4            # also demuxer=, filter=, bsf=, protocol=
ffmpeg -h filter=scale

ffmpeg -encoders               # what can I encode to?  (grep for a name)
ffmpeg -decoders
ffmpeg -muxers                 # output formats
ffmpeg -demuxers               # input formats
ffmpeg -filters
ffmpeg -pix_fmts
ffmpeg -sample_fmts
ffmpeg -layouts                # channel layouts
ffmpeg -devices
ffmpeg -version
ffmpeg -L                      # license
```

Check that an encoder exists before you use it:
```bash
ffmpeg -hide_banner -encoders 2>/dev/null | grep -E 'libx264|libx265|aac|libmp3lame|libopus|libvpx'
```
(`-hide_banner` is a standard option. It is not in the basic help, so confirm it with `ffmpeg -h long`.)

## Common Operations

### Inspect a file
```bash
# Prints streams/duration/codecs to stderr, then exits non-zero ("At least one output file must be specified") - that's expected
ffmpeg -i input.mp4
```
If `ffprobe` is installed alongside ffmpeg (the static builds include it), use it for machine-readable output.

### Convert container without re-encoding (remux)
```bash
ffmpeg -i input.mkv -c copy output.mp4
```
Fails if the target container does not support a codec. For example, some subtitle formats cannot go into MP4. Drop those streams with `-sn`, or re-encode them.

### Transcode video to H.264 + AAC
```bash
ffmpeg -i input.mov -c:v libx264 -c:a aac output.mp4
```

### Set bitrates
```bash
ffmpeg -i input.mp4 -c:v libx264 -b:v 2M -c:a aac -b:a 128k output.mp4
```
Use `-b:v`, not the bare `-b`. The help text itself says "please use -b:v". `-ab` is an alias for `-b:a`.

### Constant-quality encoding (encoder-specific options)
```bash
# crf/preset are libx264/libx265 private options - confirm with: ffmpeg -h encoder=libx264
ffmpeg -i input.mp4 -c:v libx264 -crf 23 -preset medium -c:a copy output.mp4
```

### Resize / scale video
```bash
ffmpeg -i input.mp4 -vf "scale=1280:720" -c:a copy output_720p.mp4
ffmpeg -i input.mp4 -vf "scale=-2:720"   -c:a copy output_720p.mp4   # keep aspect, even width
```
`-vf` is an alias for `-filter:v`. Filtering requires re-encoding video, so do not combine it with `-c:v copy`.

### Change frame rate / aspect
```bash
ffmpeg -i input.mp4 -r 30 output.mp4             # output frame rate
ffmpeg -i input.mp4 -aspect 16:9 -c copy out.mp4 # set display aspect ratio flag
```

### Cut / trim a clip
```bash
# Fast: seek on input (-ss before -i), copy streams. Cut points snap to keyframes.
ffmpeg -ss 00:01:30 -i input.mp4 -t 20 -c copy clip.mp4

# Frame-accurate: seek on input and re-encode
ffmpeg -ss 00:01:30 -i input.mp4 -t 20 -c:v libx264 -c:a aac clip.mp4

# From A to B on the output timeline
ffmpeg -i input.mp4 -ss 00:01:30 -to 00:01:50 -c:v libx264 -c:a aac clip.mp4
```
- `-t` sets a **duration**. `-to` sets an **end time**.
- When `-ss` comes before `-i`, timestamps are reset, so a following output `-to` behaves like a duration. Use `-t` with input seeking to avoid confusion.
- Time formats are `SS[.ms]`, such as `90` or `90.5`, or `[HH:]MM:SS[.ms]`, such as `01:30` or `00:01:30.250`.

### Extract / remove audio
```bash
ffmpeg -i video.mp4 -vn -c:a copy audio.m4a                 # copy AAC track as-is
ffmpeg -i video.mp4 -vn -c:a libmp3lame -b:a 192k audio.mp3 # re-encode to MP3
ffmpeg -i video.mp4 -vn audio.wav                            # PCM WAV
ffmpeg -i video.mp4 -an -c:v copy muted.mp4                  # drop audio
ffmpeg -i video.mkv -sn -c copy nosubs.mkv                   # drop subtitles
```

### Audio conversion: sample rate, channels, quality
```bash
ffmpeg -i in.wav -ar 44100 -ac 2 -c:a libmp3lame -b:a 192k out.mp3
ffmpeg -i in.wav -ac 1 mono.wav                      # downmix to mono
ffmpeg -i in.flac -c:a libmp3lame -aq 2 out.mp3      # VBR quality (codec-specific scale)
ffmpeg -i in.mp3 -af "volume=1.5" louder.mp3         # audio filter
```

### Add metadata
```bash
ffmpeg -i in.mp4 -c copy -metadata title="My Video" -metadata artist="Me" out.mp4
ffmpeg -i in.mkv -c copy -metadata:s:a:0 language=eng out.mkv   # per-stream
```

### Grab a thumbnail / frames
```bash
# One frame at 10s (-frames:v is listed under `ffmpeg -h long`)
ffmpeg -ss 10 -i input.mp4 -frames:v 1 thumb.jpg
# One image per second
ffmpeg -i input.mp4 -vf "fps=1" frames_%04d.png
```

### Make a GIF
```bash
ffmpeg -ss 5 -t 4 -i input.mp4 -vf "fps=10,scale=480:-1" -an out.gif
```

### Force a format / test decoding
```bash
ffmpeg -i input.h264 -f mp4 -c copy output.bin   # force container when extension is ambiguous
ffmpeg -v error -i input.mp4 -f null -           # decode everything, print only errors (integrity check)
```

## Options Reference (most used)

| Option | Scope | Description |
|--------|-------|-------------|
| `-i <file>` | input | Input file/URL |
| `-y` / `-n` | global | Overwrite / never overwrite outputs |
| `-v <loglevel>` | global | `quiet`, `error`, `warning`, `info`, `verbose`, `debug` |
| `-stats` | global | Print progress report |
| `-f <fmt>` | in/out | Force container format |
| `-ss <time>` | in/out | Start time (before `-i` = fast input seek) |
| `-t <dur>` | in/out | Duration limit |
| `-to <time>` | in/out | Stop at time |
| `-c[:spec] <codec>` | stream | Codec, `copy` = no re-encode |
| `-c:v` `-c:a` `-c:s` | stream | Alias forms: `-vcodec`, `-acodec`, `-scodec` |
| `-b:v` / `-b:a` | stream | Bitrate (`-ab` = `-b:a`) |
| `-vf` / `-af` | stream | Video / audio filter graph (`-filter:v` / `-filter:a`) |
| `-r[:spec]` | stream | Frame rate |
| `-aspect[:spec]` | stream | Aspect ratio `16:9` / `1.7777` |
| `-ar[:spec]` / `-ac[:spec]` | stream | Audio sample rate / channels |
| `-aq` | stream | Audio quality (codec-specific) |
| `-vn` / `-an` / `-sn` | output | Disable video / audio / subtitles |
| `-metadata[:spec] k=v` | output | Set metadata |

Full list: [references/options.md](references/options.md).

## Non-Interactive / Scripting Rules

- **Always pass `-y` or `-n`.** Without one, FFmpeg prompts `Overwrite? [y/N]` when the output exists. This hangs an agent or script.
- FFmpeg also reads stdin for interactive keys. In loops such as `while read f; do ffmpeg ...; done`, it consumes the loop's input. Redirect it: `ffmpeg ... < /dev/null`.
- All logging and progress goes to **stderr**, not stdout. Use `-v error` to keep logs short. Use `2>&1` to capture them.
- **Exit status**: `0` means success and non-zero means failure. Always check it. A zero exit with warnings can still produce bad output, so verify with `ffmpeg -v error -i out.mp4 -f null -`.
- Never write output to the same path as the input. FFmpeg would read and truncate the same file. Write to a temp name and then `mv`.
- Quote filter graphs (`-vf "scale=1280:-2,fps=30"`) because they contain `,`, `:`, `;` and sometimes `'`.

## Common Pitfalls

- **Wrong option placement**: `ffmpeg -i in.mp4 out.mp4 -c:v libx264` ignores `-c:v`. Options must come *before* the file they affect.
- **`-c copy` plus `-vf`/`-af`** gives an error. Filtering needs re-encoding of that stream type. You can still copy the other type, as in `-vf ... -c:a copy`.
- **Copy-mode cuts are not frame-accurate.** They start at the nearest keyframe, which can cause a black or frozen start. Re-encode for precise cuts.
- **Odd dimensions with H.264** (`width not divisible by 2`): use `-2` instead of `-1` in `scale`.
- **Encoder not found** (`Unknown encoder 'libx265'`): check `ffmpeg -encoders`. Distro builds may lack some libraries. The johnvansickle static builds include many.
- **Container/codec mismatch** on remux: pick a compatible container (MKV accepts almost anything), or re-encode the offending stream.
- `-r` before `-i` overrides the input's assumed frame rate. After `-i`, it converts the output rate.
- `-aq` and quality scales are encoder-specific. Check `ffmpeg -h encoder=<name>`.

More: [references/troubleshooting.md](references/troubleshooting.md). Recipes and batch scripts: [references/examples.md](references/examples.md).

## See Also

- `man ffmpeg`, `man ffmpeg-filters`, `man ffmpeg-codecs`, `man ffmpeg-formats`
- `ffprobe` (inspection), `ffplay` (playback)
- Official docs: https://ffmpeg.org/documentation.html
- Static builds: https://johnvansickle.com/ffmpeg/

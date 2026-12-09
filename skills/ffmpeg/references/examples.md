# ffmpeg Examples

These recipes always use `-y` or `-n` so they never block on a prompt. Check that the encoders exist first with `ffmpeg -encoders`.

## Conversion

```bash
# MKV -> MP4 without re-encoding
ffmpeg -n -i in.mkv -c copy out.mp4

# Drop subtitles that MP4 can't hold, copy the rest
ffmpeg -n -i in.mkv -sn -c copy out.mp4

# Any video -> broadly compatible H.264/AAC MP4
ffmpeg -y -i in.avi -c:v libx264 -c:a aac -b:a 128k out.mp4

# Re-encode video only, keep original audio
ffmpeg -y -i in.mp4 -c:v libx264 -c:a copy out.mp4

# WebM (VP9 + Opus)
ffmpeg -y -i in.mp4 -c:v libvpx-vp9 -b:v 1M -c:a libopus -b:a 96k out.webm
```

## Size Reduction

```bash
# Target bitrate
ffmpeg -y -i in.mp4 -c:v libx264 -b:v 1M -c:a aac -b:a 96k smaller.mp4

# Constant quality (verify options: ffmpeg -h encoder=libx264)
ffmpeg -y -i in.mp4 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k smaller.mp4

# Downscale + lower frame rate
ffmpeg -y -i in.mp4 -vf "scale=-2:720" -r 24 -c:v libx264 -c:a aac small720.mp4
```

## Trimming

```bash
# Quick lossless cut (keyframe-aligned): 20 s starting at 1:30
ffmpeg -y -ss 00:01:30 -i in.mp4 -t 20 -c copy cut.mp4

# Accurate cut with re-encode
ffmpeg -y -ss 00:01:30 -i in.mp4 -t 20 -c:v libx264 -c:a aac cut.mp4

# First 60 seconds only
ffmpeg -y -i in.mp4 -t 60 -c copy first_minute.mp4
```

## Audio

```bash
# Extract audio as MP3
ffmpeg -y -i video.mp4 -vn -c:a libmp3lame -b:a 192k audio.mp3

# WAV -> FLAC (lossless)
ffmpeg -y -i in.wav -c:a flac out.flac

# 48 kHz stereo -> 16 kHz mono WAV (e.g. for speech recognition)
ffmpeg -y -i in.wav -ar 16000 -ac 1 out_16k_mono.wav

# Boost volume
ffmpeg -y -i in.mp3 -af "volume=2.0" -c:a libmp3lame -b:a 192k louder.mp3

# Mute a video
ffmpeg -y -i in.mp4 -an -c:v copy muted.mp4
```

## Images and Frames

```bash
# Thumbnail at 5 s
ffmpeg -y -ss 5 -i in.mp4 -frames:v 1 thumb.jpg

# One frame every 10 seconds
ffmpeg -y -i in.mp4 -vf "fps=1/10" shot_%03d.jpg

# Image sequence -> video
ffmpeg -y -r 25 -i frame_%04d.png -c:v libx264 out.mp4

# Short GIF
ffmpeg -y -ss 3 -t 5 -i in.mp4 -vf "fps=12,scale=480:-1" -an out.gif
```
In `frame_%04d.png`, `%04d` is a printf-style counter that FFmpeg expands. Quote the pattern if your shell treats `%` specially.

## Metadata

```bash
ffmpeg -y -i in.mp3 -c copy -metadata title="Track 1" -metadata artist="Band" tagged.mp3
ffmpeg -y -i in.mkv -c copy -metadata:s:a:0 language=eng -metadata:s:s:0 language=eng out.mkv
```

## Concatenation (same codecs, concat demuxer)

```bash
# list.txt contains lines like:  file '/abs/path/part1.mp4'
printf "file '%s'\n" "$PWD"/part*.mp4 > list.txt
ffmpeg -y -f concat -safe 0 -i list.txt -c copy joined.mp4
```
Verify `-safe` with `ffmpeg -h demuxer=concat`. The inputs must share codecs and parameters. If they don't, re-encode each input to a common format first.

## Verification

```bash
# Decode whole file, show only errors; exit status non-zero on fatal errors
ffmpeg -v error -i out.mp4 -f null - && echo OK
```

## Batch Processing (shell)

```bash
#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
for f in *.mov; do
  ffmpeg -n -v error -i "$f" -c:v libx264 -c:a aac "out/${f%.*}.mp4" < /dev/null
done
```
- `< /dev/null` stops ffmpeg from consuming the loop's stdin.
- Quote `"$f"` so filenames with spaces work.
- `-n` skips files that are already converted.

## In-place Update (safe pattern)

```bash
ffmpeg -y -i video.mp4 -c copy -metadata title="New" video.tmp.mp4 && mv video.tmp.mp4 video.mp4
```

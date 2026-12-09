# ffmpeg Troubleshooting

## Quick Diagnostics

```bash
ffmpeg -version                    # version + build configuration (enabled libraries)
ffmpeg -i input.ext                # show streams (exits non-zero: no output given - normal)
ffmpeg -encoders | grep <name>     # is the encoder compiled in?
ffmpeg -muxers   | grep <name>     # is the output format available?
ffmpeg -v debug -i in.mp4 -f null -   # verbose decode for hard problems
```

## Common Issues

### Command hangs waiting for input
**Cause**: The output exists and FFmpeg is asking `Overwrite? [y/N]`. Another cause is FFmpeg reading stdin inside a loop.
**Fix**: Add `-y` (overwrite) or `-n` (skip). Redirect stdin with `< /dev/null`.

### Option silently has no effect
**Cause**: The option is in the wrong position. It sits after the output file, or it is an output option placed before `-i`.
**Fix**: Put input options right before their `-i` and output options right before the output filename. FFmpeg warns about trailing options. Read stderr.

### `Unknown encoder 'xyz'` / `Encoder not found`
**Fix**: List the encoders with `ffmpeg -encoders` and choose an available one. Alternatively, install a fuller build, such as the static build from johnvansickle.com.

### `Filtering and streamcopy cannot be used together`
**Cause**: `-vf`/`-af` was combined with `-c copy` for the same stream type.
**Fix**: Re-encode that stream type, for example `-vf ... -c:v libx264 -c:a copy`.

### `Could not find tag for codec ... in stream #N, codec not currently supported in container`
**Cause**: The target container cannot hold that codec. This often happens with subtitles or uncommon audio going into MP4.
**Fix**: Drop the stream (`-sn`/`-an`), re-encode it (`-c:a aac`), or use MKV.

### `height not divisible by 2` / `width not divisible by 2` (libx264)
**Fix**: Scale with `-2` for the auto dimension, as in `-vf "scale=-2:720"`.

### Cut clip starts with black/frozen frames or wrong start time
**Cause**: A `-c copy` cut must start on a keyframe.
**Fix**: Re-encode, as in `-ss T -i in -t D -c:v libx264 -c:a aac out.mp4`.

### Clip is longer/shorter than expected
**Cause**: `-t` was confused with `-to`. `-t` is a duration and `-to` is an end time. Input `-ss` also resets timestamps to 0.
**Fix**: Use `-ss` before `-i` together with `-t <duration>`.

### Audio/video out of sync after conversion
**Try**: Re-encode both streams instead of copying one of them. Check the input with `ffmpeg -i`.

### `No such filter: 'xyz'`
**Fix**: Run `ffmpeg -filters`, then `ffmpeg -h filter=<name>` to see its options. Check the quoting of the filter graph as well.

### Output corrupted / partial
**Cause**: A disk was full, the process was interrupted, or the output path matched the input path.
**Fix**: Write to a separate temp file, check the exit status, and verify with `ffmpeg -v error -i out -f null -`.

## Log Levels

`-v quiet | panic | fatal | error | warning | info (default) | verbose | debug | trace`. All log output goes to stderr.

## Getting Help

- `man ffmpeg`, `ffmpeg -h full`, `ffmpeg -h type=name`
- https://ffmpeg.org/documentation.html
- https://trac.ffmpeg.org/wiki

# ffmpeg Options Reference

This reference covers the options from `ffmpeg --help` for version 7.0.2-static. For more options, run `ffmpeg -h long` or `ffmpeg -h full`. For codec-, format- or filter-specific options, run `ffmpeg -h type=name`, where the type is one of `encoder`, `decoder`, `muxer`, `demuxer`, `filter`, `bsf` or `protocol`.

## Command Structure

```
ffmpeg [options] [[infile options] -i infile]... {[outfile options] outfile}...
```

Options apply to the next input (`-i`) or output filename that follows them.

## Stream Specifiers

Per-stream options can be followed by `:<stream_spec>`:

| Spec | Meaning |
|------|---------|
| `v` | all video streams |
| `a` | all audio streams |
| `s` | all subtitle streams |
| `N` | stream index N |
| `a:1` | second audio stream (0-based) |

Examples: `-c:v libx264`, `-c:a:1 aac`, `-b:a 128k`, `-metadata:s:a:0 language=eng`. See `man ffmpeg` for the full syntax.

## Help / Information

| Option | Description |
|--------|-------------|
| `-h` | Basic options |
| `-h long` | More options |
| `-h full` | All options, including format/codec specific ones (very long) |
| `-h type=name` | Options for a named decoder/encoder/demuxer/muxer/filter/bsf/protocol |
| `-L` | Show license |
| `-version` | Show version |
| `-muxers` | Available muxers (output formats) |
| `-demuxers` | Available demuxers (input formats) |
| `-devices` | Available devices |
| `-decoders` | Available decoders |
| `-encoders` | Available encoders |
| `-filters` | Available filters |
| `-pix_fmts` | Available pixel formats |
| `-layouts` | Standard channel layouts |
| `-sample_fmts` | Available audio sample formats |

## Global Options

| Option | Description |
|--------|-------------|
| `-v <loglevel>` | Logging level (`quiet`, `panic`, `fatal`, `error`, `warning`, `info`, `verbose`, `debug`, `trace`) |
| `-y` | Overwrite output files without asking |
| `-n` | Never overwrite output files (exit if the output exists) |
| `-stats` | Print progress report during encoding |

## Per-File Options (input and output)

| Option | Description |
|--------|-------------|
| `-f <fmt>` | Force container format (otherwise auto-detected from content/extension) |
| `-t <duration>` | Stop after the given duration |
| `-to <time_stop>` | Stop when the given time is reached |
| `-ss <time_off>` | Start at the given time. As an input option it seeks the input (fast). As an output option it decodes and discards until that point (slower, accurate). |

## Per-File Options (output only)

| Option | Description |
|--------|-------------|
| `-metadata[:<spec>] <key=value>` | Add metadata (global, or per stream with e.g. `:s:a:0`) |

## Per-Stream Options

| Option | Description |
|--------|-------------|
| `-c[:<stream_spec>] <codec>` | Select encoder (output) or decoder (input). `copy` copies the stream without re-encoding |
| `-filter[:<stream_spec>] <filter_graph>` | Apply filters to audio/video |

## Video Options

| Option | Description |
|--------|-------------|
| `-r[:<stream_spec>] <rate>` | Override input frame rate (as input opt) or convert output frame rate (Hz, fraction, or abbreviation) |
| `-aspect[:<stream_spec>] <aspect>` | Aspect ratio (`4:3`, `16:9`, `1.3333`, `1.7777`) |
| `-vn` | Disable video |
| `-vcodec <codec>` | Alias for `-c:v` |
| `-vf <filter_graph>` | Alias for `-filter:v` |
| `-b <bitrate>` | Video bitrate (prefer `-b:v`) |

## Audio Options

| Option | Description |
|--------|-------------|
| `-aq <quality>` | Audio quality (codec-specific) |
| `-ar[:<stream_spec>] <rate>` | Audio sampling rate in Hz |
| `-ac[:<stream_spec>] <channels>` | Number of audio channels |
| `-an` | Disable audio |
| `-acodec <codec>` | Alias for `-c:a` |
| `-ab <bitrate>` | Alias for `-b:a` |
| `-af <filter_graph>` | Alias for `-filter:a` |

## Subtitle Options

| Option | Description |
|--------|-------------|
| `-sn` | Disable subtitles |
| `-scodec <codec>` | Alias for `-c:s` |

## Options Outside the Basic Help

These options are standard but appear only in `ffmpeg -h long`/`-h full` or in encoder help. Confirm them on the local build before you rely on them:

| Option | Where to confirm | Purpose |
|--------|------------------|---------|
| `-map <spec>` | `ffmpeg -h long` | Choose exactly which input streams go to the output |
| `-frames:v <n>` | `ffmpeg -h long` | Stop after n video frames |
| `-hide_banner` | `ffmpeg -h long` | Suppress the build/config banner |
| `-crf <n>`, `-preset <name>` | `ffmpeg -h encoder=libx264` | x264/x265 constant-quality and speed settings |
| `-safe 0` | `ffmpeg -h demuxer=concat` | Allow absolute/unsafe paths in a concat list |

## Value Formats

- **Time/duration**: `SS[.ms]` such as `90` or `1.5`, or `[HH:]MM:SS[.ms]` such as `01:30` or `00:01:30.500`.
- **Bitrate**: `128k`, `2M`, `2500k`.
- **Frame rate**: `30`, `29.97`, `30000/1001`, or abbreviations such as `ntsc` and `pal`.

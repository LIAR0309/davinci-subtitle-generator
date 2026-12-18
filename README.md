# DaVinci Resolve Text+ Subtitle Generator

[English](README.md) | [日本語](README.ja.md)

[![CI](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml)

A Windows-focused production automation tool that automatically places pre-configured `Text+` subtitles onto a DaVinci Resolve timeline from audio or SRT.

## Overview

It consolidates the repetitive video-editing work of "transcription, SRT formatting, subtitle clip creation, and font/outline/position adjustment" into Python scripts and JSON configuration. You can use either a setup that only converts SRT, or a setup that generates subtitles directly from audio with faster-whisper.

## Problem

Pasting subtitles into `Text+` one by one and aligning their start position, duration, line breaks, font, and outline takes time, and mistakes increase on long-form videos.

## Solution

It converts SRT timestamps to timeline frames and inserts a `Text+` clip for each subtitle. For audio input, faster-whisper running in a separate process generates the SRT first and passes it to the same pipeline, so recognition processing and Resolve operations are separated and faults can be isolated.

## Features

| Feature | Detail |
| --- | --- |
| SRT → Text+ | Creates subtitle clips on the timeline aligned to timestamps |
| Audio → subtitle | Converts audio/video to SRT with faster-whisper and processes it continuously |
| CPU / CUDA | Select `device` and `compute_type` in JSON |
| Styling | font, size, tracking, line spacing, position, outline, shadow |
| Text processing | Configure automatic line wrapping, minimum duration, and clip-end gap |
| Presets | Assists with effect/font presets and Text+ template generation |
| Installation | PowerShell installer that places files in Resolve's Utility scripts directory |
| Diagnostics | Writable log directory and processing-result log |

## Architecture

```mermaid
flowchart LR
    A[Audio or video] --> B[faster-whisper]
    B --> C[SRT file]
    D[Existing SRT] --> E[SRT parser]
    C --> E
    E --> F[Timestamp to timeline frames]
    G[JSON configuration] --> H[Text+ style and presets]
    F --> I[DaVinci Resolve Scripting API]
    H --> I
    I --> J[Text+ clips on timeline]
    I --> K[Log file]
```

## Requirements

- DaVinci Resolve with Fusion `Text+` and scripting support
- Python 3.9 or newer for standalone utilities
- Windows PowerShell for the provided installers
- `faster-whisper` for audio transcription
- FFmpeg support available to the transcription stack for the selected media format
- NVIDIA CUDA environment only when `device` is set to `cuda`; CPU mode is supported

Resolve/Fusion behavior differs by version and title template. The full timeline integration is **not locally verifiable without DaVinci Resolve**.

## Installation

Open PowerShell in the project directory:

```powershell
.\install_windows.ps1
```

To enable audio transcription:

```powershell
.\install_transcription_deps_windows.ps1
```

The main scripts are installed under:

```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\TextPlusSubtitleGenerator
```

Restart Resolve, then open the script from `Workspace > Scripts > Utility`.

Manual script locations:

- macOS: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/`
- Linux: `~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/`

The included PowerShell installer is Windows-specific; macOS/Linux installation has not been automated.

## Usage

### Convert an existing SRT

1. Open the target timeline and confirm its frame rate.
2. Run `TextPlusSubtitleGenerator` from Resolve.
3. Select an `.srt` file, or set `input_srt` in `subtitle_settings.json`.
4. Review the generated clips, timing, line breaks, and style.

### Transcribe audio and create Text+

1. Set the model/device options in `transcription_settings.json`.
2. Run `AudioToTextPlusSubtitleGenerator`.
3. Select an audio or video file.
4. The tool generates `.whisper.srt`, then inserts the resulting subtitles.

Exporting a WAV from the Resolve timeline first is the most predictable input path. Direct video input depends on codec support.

## Configuration

### `subtitle_settings.json`

- `input_srt`, `title_name`, `gap_frames`, `minimum_duration_frames`
- `max_chars_per_line`, `wrap_enabled`
- `text.font`, `text.style`, `text.size`, `text.line_spacing`, `text.tracking`
- `layout.horizontal_anchor`, `layout.vertical_anchor`, `layout.alignment`
- `color`, `outline`, `shadow`, `background`
- effect/font preset selection and `logging`

### `transcription_settings.json`

- `audio_input`, `output_srt`, `python_executable`
- `model`, `language`, `task`
- `device`, `compute_type`, `beam_size`, `vad_filter`
- `condition_on_previous_text`, `initial_prompt`
- `max_line_width`, `max_line_count`

Keep user-specific absolute paths out of commits. Empty input/output fields trigger runtime selection or derived output paths.

## Design / engineering decisions

- **Separate transcription process:** Resolve's embedded Python does not need to host the full ML stack.
- **JSON rather than code edits:** Editors can adjust typography and recognition settings without modifying scripts.
- **Frame-based placement:** SRT seconds are converted using the active timeline frame rate.
- **Writable fallback directory:** Logs and generated state avoid assuming the installed script directory is writable.
- **Graceful API variation:** The code checks multiple Resolve/Fusion object paths because available methods differ by version and context.

## Limitations

- Generated subtitle timing still requires editorial review.
- Whisper model downloads require network access and disk space on first use.
- Background/shading controls can vary between `Text+` templates and Resolve versions.
- Changing the timeline frame rate after generation will misalign clips.
- Drop-frame timecode and complex timeline offsets need representative project testing.
- No automated Resolve integration test is included; current local checks cover Python syntax and pure helper behavior only.

## Troubleshooting

- **Script does not appear:** confirm the install directory, restart Resolve, and check `Workspace > Scripts > Utility`.
- **Python/faster-whisper not found:** set `python_executable` to the interpreter where the optional requirements are installed.
- **CUDA failure:** use `device: "cpu"` with `compute_type: "int8"`, or verify the CUDA/runtime combination supported by faster-whisper.
- **No file dialog:** set `input_srt` or `audio_input` temporarily in the matching JSON file.
- **Wrong font:** select the font once in Resolve and copy the displayed/PostScript name into the settings.
- **Incorrect clip length:** verify timeline FPS before import and inspect the generated log.

## Future improvements

- Expand unit tests to configuration merge, preset selection, and malformed SRT cases
- Dry-run mode that produces a clip plan without changing the timeline
- Progress/cancel UI for long transcription jobs
- Preset preview and validation before clip generation
- Verified compatibility matrix across Resolve versions and operating systems

## License

MIT License. See [LICENSE](LICENSE).

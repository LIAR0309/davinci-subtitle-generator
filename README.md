# DaVinci Resolve Text+ Subtitle Generator

[![CI](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml)

音声またはSRTから、DaVinci Resolveのタイムラインへ設定済み`Text+`字幕を自動配置するWindows中心の制作自動化ツールです。

## Overview

動画編集で繰り返し発生する「文字起こし、SRT整形、字幕クリップ作成、フォント/縁取り/位置調整」を、Python scriptsとJSON設定へまとめています。SRTだけを変換する構成と、faster-whisperで音声から一気に生成する構成の両方を利用できます。

## Problem

字幕を1件ずつ`Text+`へ貼り、開始位置、長さ、改行、フォント、縁取りを揃える作業は時間がかかり、長尺動画ではミスも増えます。

## Solution

SRTのtimestampをtimeline frameへ変換し、各字幕に対応する`Text+` clipを挿入します。音声入力時は別processのfaster-whisperでSRTを生成してから同じpipelineへ渡すため、認識処理とResolve操作を分離して障害を切り分けられます。

## Features

| Feature | Detail |
| --- | --- |
| SRT → Text+ | timestampに合わせてtimelineへsubtitle clipを作成 |
| Audio → subtitle | faster-whisperで音声/動画をSRT化して連続処理 |
| CPU / CUDA | `device`と`compute_type`をJSONで選択 |
| Styling | font、size、tracking、line spacing、position、outline、shadow |
| Text processing | 自動改行、最短尺、clip末尾gapを設定 |
| Presets | effect/font presetとText+ template生成を補助 |
| Installation | ResolveのUtility scripts directoryへ配置するPowerShell installer |
| Diagnostics | writable log directoryと処理結果log |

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

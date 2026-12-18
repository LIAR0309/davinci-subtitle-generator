# DaVinci Resolve Text+ Subtitle Generator

[English](README.md) | [日本語](README.ja.md)

[![CI](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/LIAR0309/davinci-subtitle-generator/actions/workflows/ci.yml)

音声またはSRTから、DaVinci Resolveのタイムラインへ設定済み`Text+`字幕を自動配置するWindows中心の制作自動化ツールです。

## 概要

動画編集で繰り返し発生する「文字起こし、SRT整形、字幕クリップ作成、フォント/縁取り/位置調整」を、Python scriptsとJSON設定へまとめています。SRTだけを変換する構成と、faster-whisperで音声から一気に生成する構成の両方を利用できます。

## 課題

字幕を1件ずつ`Text+`へ貼り、開始位置、長さ、改行、フォント、縁取りを揃える作業は時間がかかり、長尺動画ではミスも増えます。

## 解決策

SRTのtimestampをtimeline frameへ変換し、各字幕に対応する`Text+` clipを挿入します。音声入力時は別processのfaster-whisperでSRTを生成してから同じpipelineへ渡すため、認識処理とResolve操作を分離して障害を切り分けられます。

## 機能

| 機能 | 詳細 |
| --- | --- |
| SRT → Text+ | timestampに合わせてtimelineへsubtitle clipを作成 |
| Audio → subtitle | faster-whisperで音声/動画をSRT化して連続処理 |
| CPU / CUDA | `device`と`compute_type`をJSONで選択 |
| Styling | font、size、tracking、line spacing、position、outline、shadow |
| Text processing | 自動改行、最短尺、clip末尾gapを設定 |
| Presets | effect/font presetとText+ template生成を補助 |
| Installation | ResolveのUtility scripts directoryへ配置するPowerShell installer |
| Diagnostics | writable log directoryと処理結果log |

## アーキテクチャ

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

## 要件

- Fusion `Text+`とスクリプティングに対応したDaVinci Resolve
- スタンドアロンユーティリティ用のPython 3.9以降
- 付属インストーラー用のWindows PowerShell
- 音声文字起こし用の`faster-whisper`
- 選択したメディア形式に対応し、文字起こしスタックから利用できるFFmpegサポート
- `device`を`cuda`に設定する場合のみNVIDIA CUDA環境が必要。CPUモードにも対応

Resolve/Fusionの挙動はバージョンとタイトルテンプレートによって異なります。タイムライン統合全体は**DaVinci Resolveなしではローカルで検証できません**。

## インストール

プロジェクトディレクトリでPowerShellを開きます：

```powershell
.\install_windows.ps1
```

音声文字起こしを有効化する場合：

```powershell
.\install_transcription_deps_windows.ps1
```

メインスクリプトは以下にインストールされます：

```text
%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\TextPlusSubtitleGenerator
```

Resolveを再起動し、`Workspace > Scripts > Utility`からスクリプトを開いてください。

手動配置先：

- macOS: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/`
- Linux: `~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/`

付属のPowerShellインストーラーはWindows専用です。macOS/Linux向けインストールは自動化されていません。

## 使い方

### 既存のSRTを変換する

1. 対象のタイムラインを開き、フレームレートを確認します。
2. Resolveから`TextPlusSubtitleGenerator`を実行します。
3. `.srt`ファイルを選択するか、`subtitle_settings.json`で`input_srt`を設定します。
4. 生成されたクリップ、タイミング、改行、スタイルを確認します。

### 音声を文字起こししてText+を作成する

1. `transcription_settings.json`でモデル/デバイスのオプションを設定します。
2. `AudioToTextPlusSubtitleGenerator`を実行します。
3. 音声または動画ファイルを選択します。
4. ツールが`.whisper.srt`を生成し、結果の字幕を挿入します。

Resolveのタイムラインから先にWAVを書き出す方法が、最も予測可能な入力経路です。動画を直接入力できるかどうかはコーデック対応に依存します。

## 設定

### `subtitle_settings.json`

- `input_srt`, `title_name`, `gap_frames`, `minimum_duration_frames`
- `max_chars_per_line`, `wrap_enabled`
- `text.font`, `text.style`, `text.size`, `text.line_spacing`, `text.tracking`
- `layout.horizontal_anchor`, `layout.vertical_anchor`, `layout.alignment`
- `color`, `outline`, `shadow`, `background`
- effect/font presetの選択と`logging`

### `transcription_settings.json`

- `audio_input`, `output_srt`, `python_executable`
- `model`, `language`, `task`
- `device`, `compute_type`, `beam_size`, `vad_filter`
- `condition_on_previous_text`, `initial_prompt`
- `max_line_width`, `max_line_count`

ユーザー固有の絶対パスはコミットに含めないでください。入力/出力フィールドが空の場合、実行時の選択または派生した出力パスが使われます。

## 設計 / エンジニアリング上の判断

- **文字起こしプロセスの分離：** Resolveの組み込みPythonがMLスタック全体をホストする必要がありません。
- **コード編集ではなくJSON：** 編集者はスクリプトを変更せずに、タイポグラフィと認識設定を調整できます。
- **フレームベースの配置：** SRTの秒数は、アクティブなタイムラインのフレームレートを使って変換されます。
- **書き込み可能なフォールバックディレクトリ：** ログと生成状態は、インストール先スクリプトディレクトリが書き込み可能であることを前提としません。
- **APIの違いへの柔軟な対応：** 利用可能なメソッドがバージョンとコンテキストによって異なるため、コードは複数のResolve/Fusionオブジェクトパスを確認します。

## 制限事項

- 生成された字幕のタイミングには、依然として編集上の確認が必要です。
- Whisperモデルのダウンロードには、初回使用時にネットワークアクセスとディスク容量が必要です。
- 背景/シェーディングの制御は、`Text+`テンプレートとResolveのバージョンによって異なる場合があります。
- 生成後にタイムラインのフレームレートを変更すると、クリップがずれてしまいます。
- ドロップフレームタイムコードと複雑なタイムラインオフセットには、代表的なプロジェクトでのテストが必要です。
- Resolveの自動統合テストは含まれていません。現在のローカルチェックは、Pythonの構文と純粋なヘルパーの挙動のみを対象としています。

## トラブルシューティング

- **スクリプトが表示されない：** インストールディレクトリを確認し、Resolveを再起動して、`Workspace > Scripts > Utility`を確認してください。
- **Python/faster-whisperが見つからない：** `python_executable`を、オプション要件がインストールされているインタープリターに設定してください。
- **CUDAの失敗：** `compute_type: "int8"`とともに`device: "cpu"`を使うか、faster-whisperが対応するCUDA/ランタイムの組み合わせを確認してください。
- **ファイルダイアログが表示されない：** 対応するJSONファイルで`input_srt`または`audio_input`を一時的に設定してください。
- **フォントが違う：** Resolveで一度フォントを選択し、表示名/PostScript名を設定にコピーしてください。
- **クリップの長さが正しくない：** インポート前にタイムラインのFPSを確認し、生成されたログを調べてください。

## 今後の改善

- 設定のマージ、プリセット選択、不正なSRTのケースへユニットテストを拡張する
- タイムラインを変更せずにクリッププランを生成するドライランモード
- 長い文字起こしジョブ向けの進捗/キャンセルUI
- クリップ生成前のプリセットプレビューと検証
- Resolveのバージョンとオペレーティングシステムにまたがる、検証済みの互換性マトリクス

## ライセンス

MIT License。詳細は[LICENSE](LICENSE)を参照してください。

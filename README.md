# LETHE;RECALL 体験版

- `site/` … 公開用（Cloudflare Pages の出力ディレクトリ）。ビルド不要の静的ファイル。
- `src/` … エンジン・台本・ビルドスクリプト。

## Cloudflare Pages の設定
- Framework preset: None
- Build command: （空欄）
- Build output directory: `site`

## 更新手順
`src/` で `EXT=1 python3 build3.py` → 生成された `dist/` を `site/` に置き換えてコミット。
- 元素材（背景・立ち絵・OP動画）はリポジトリ外。手元に無いものは `site/assets`（公開版）をそのまま流用するため、素材を変えなければ dist は site と完全一致する。
- 素材を差し替えるときは `raw/bg/`・`raw/pack8/out/`・`src/op_full.mp4` に置く（環境変数 `LETHE_BG` / `LETHE_CHARA` でも指定可）。`raw/` は git 管理外。

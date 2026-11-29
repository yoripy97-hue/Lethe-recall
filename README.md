# LETHE;RECALL 体験版

- `site/` … 公開用（Cloudflare Pages の出力ディレクトリ）。ビルド不要の静的ファイル。
- `src/` … エンジン・台本・ビルドスクリプト。

## Cloudflare Pages の設定
- Framework preset: None
- Build command: （空欄）
- Build output directory: `site`

## 更新手順
`src/` で `EXT=1 python3 build3.py` → 生成された `dist/` を `site/` に置き換えてコミット。
（背景・立ち絵の元素材はリポジトリ外。ビルドは作業環境で行う）

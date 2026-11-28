# 195か国一括統合結果

v0.18.0ではv0.17.0の148か国を完全保持し、TeX Liveに含まれるworldflags素材から47か国の国旗画像を実際に描画して追加。195か国・975国旗盤面・780知育カードがランタイムに統合済み。`IMPORT-REPORT.json` は pending=[]。

`render_worldflags.py` で47国の素材を再生成できる（TeX Live worldflags 2023-11-12、pdflatex、PyMuPDF、Pillow）。既に画像は同梱しているため、Xcodeでのビルドにこれらのツールは不要。`bulk_import.py --require-all` で素材と準備済みの参照盤面・知育カードの統合を再現できる。外部素材は取得元・ハッシュを記録。承認一覧は技術統合を許可するもので、法的・編集的な正式承認ではない。

正式販売前の個別校閲は残る。内部テスト用と正式公開用を区別すること。最新の工程は TESTFLIGHT-HANDOFF.md。

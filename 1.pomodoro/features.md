# ポモドーロタイマー 実装機能一覧

## フロントエンド

### タイマー機能
- [ ] カウントダウン表示（`MM:SS` 形式）
- [ ] 開始 / 一時停止 / 再開
- [ ] リセット
- [ ] モード切替（作業中 → 短休憩 → 長休憩）
- [ ] セッション完了の自動検知（残り0秒）
- [ ] 4セッションごとに長休憩へ切替

### UI表示
- [ ] 円形プログレスバー（`conic-gradient` または SVG）
- [ ] モードラベル切替（「作業中」/「休憩中」）
- [ ] 開始/リセットボタンの状態反映（実行中はラベル変化）
- [ ] 今日の進捗カード（完了数・集中時間）

### API通信
- [ ] セッション完了時に `POST /api/progress/complete` 送信
- [ ] ページ読込時に `GET /api/progress/today` で進捗取得・反映

---

## バックエンド（Flask）

### App基盤
- [ ] App Factory（`create_app()`）
- [ ] Blueprint分割（`page.py` / `api.py`）
- [ ] 設定クラス（`config.py`：作業/休憩秒数、環境設定）

### API
- [ ] `GET /` — `index.html` 配信（設定値埋め込み）
- [ ] `GET /api/progress/today` — 完了数・集中時間を返却
- [ ] `POST /api/progress/complete` — セッション完了の記録
- [ ] API入力バリデーション（`mode`, `duration_seconds` の不正値対策）

### ドメイン / サービス
- [ ] `timer_rules.py` — 状態遷移の純粋関数（`reduce_timer_state`）
- [ ] `models.py` — `SessionProgress` データ構造
- [ ] `ProgressService` — 集計・加算ロジック

### 永続化
- [ ] `IProgressRepository`（抽象基底クラス）
- [ ] `MemoryRepository`（開発/テスト用）
- [ ] `SQLiteRepository`（本番用）

---

## テスト

- [ ] `timer_rules.py` のユニットテスト（状態遷移・境界値）
- [ ] `ProgressService` のユニットテスト（集計・異常系）
- [ ] Flask test client による API 統合テスト
- [ ] `timer_engine.js` のユニットテスト（Vitest）
- [ ] `timer_view.js` の DOM 描画テスト（jsdom）

---

## 優先度まとめ

| フェーズ | 内容 |
|---|---|
| 1（必須） | App Factory・Blueprint・タイマーUI（表示/開始/リセット/円形進捗） |
| 2（必須） | API連携・進捗保存・進捗カード |
| 3（推奨） | 長休憩ルール・入力バリデーション・テスト整備 |
| 4（任意） | 設定画面・E2Eテスト |

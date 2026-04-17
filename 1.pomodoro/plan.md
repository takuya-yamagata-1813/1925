# ポモドーロタイマー 段階的実装計画

## 0. この計画の粒度方針

実装粒度は「1タスク = 半日〜1日で完了、レビューしやすく、テスト可能」を基準にします。

- 大粒度: フェーズ（土台構築、タイマーMVP、API連携、テスト整備）
- 中粒度: 1機能まとまり（例: App Factory導入、タイマー状態遷移実装）
- 小粒度: 実装タスク（例: STARTイベント処理、POST API入力バリデーション）

この構成により、機能一覧とアーキテクチャ案を満たしつつ、段階ごとに動作確認できる進め方にします。

---

## 1. 実装フェーズ全体像

| フェーズ | 目的 | 目安 | 成果物 |
|---|---|---|---|
| Phase 1 | Flask基盤と画面の最小表示を作る | 1-2日 | App Factory, Blueprint, 最小index表示 |
| Phase 2 | フロントのタイマーMVPを完成させる | 2-3日 | 開始/一時停止/再開/リセット、円形進捗 |
| Phase 3 | API連携と進捗表示をつなぐ | 1-2日 | today取得、complete記録、進捗カード更新 |
| Phase 4 | ドメイン分離と長休憩ルールを固める | 1-2日 | timer_rules, ProgressService, 4セッションごと長休憩 |
| Phase 5 | バリデーションと永続化を強化する | 1-2日 | 入力検証、Repository抽象、SQLite対応 |
| Phase 6 | テスト整備とリファクタリング | 2-3日 | 単体/統合テスト、最終品質確認 |

---

## 2. フェーズ別の詳細タスク

## Phase 1: Flask土台（必須）

### 目的
- 単体app.pyから、拡張しやすい構成へ移行する。

### タスク
1. ディレクトリ再編
- appパッケージ作成（routes, services, domain, repositories）
- templates/staticの配置準備

2. App Factory導入
- create_app()を実装
- config.pyに設定クラスを作成（作業秒数、短休憩秒数、長休憩秒数）

3. Blueprint分割
- page.pyでGET /を実装
- api.pyは空でもよいのでBlueprintを先に作成

4. 初期画面配信
- index.htmlの最小レイアウト作成
- サーバー設定値をテンプレートへ埋め込み

### 完了条件
- ブラウザで/が表示される
- create_app()経由でアプリ起動できる
- routesがBlueprint経由で登録されている

### 検証
- 手動: /アクセス確認
- 最小統合テスト: GET / が200を返す

---

## Phase 2: タイマーMVP（必須）

### 目的
- UIモックに近い体験を、フロント単体で成立させる。

### タスク
1. UI骨組み作成
- タイトル、モード表示、時間表示、操作ボタン、進捗カード枠
- モバイル優先レイアウト

2. timer_engine.js実装
- 状態: mode, run_state, remaining_seconds, completed_work_sessions
- イベント: START, PAUSE, RESUME, RESET, TICK, COMPLETE
- 0秒到達でCOMPLETE発火

3. timer_view.js実装
- MM:SSフォーマット表示
- ボタンラベル切替（開始/一時停止/再開）
- モードラベル切替（作業中/休憩中）

4. 円形プログレス実装
- conic-gradientまたはSVGで進捗描画
- 経過率に応じて更新

5. app.jsで初期化
- engineとviewを接続
- setInterval管理

### 完了条件
- 開始/一時停止/再開/リセットが動作
- 0秒で次モードに遷移
- 円形進捗が時間経過に追従

### 検証
- 手動: 一連操作の確認
- 単体テスト準備: engineをDOM非依存に保つ

---

## Phase 3: API連携（必須）

### 目的
- セッション完了と当日進捗をサーバーと同期する。

### タスク
1. APIエンドポイント実装
- GET /api/progress/today
- POST /api/progress/complete

2. api_client.js実装
- getTodayProgress()
- postSessionComplete(mode, duration_seconds)

3. 画面連携
- ページ初期表示でtoday取得
- セッション完了時にcomplete送信
- 送信成功後に進捗カード再描画

### 完了条件
- 初期表示時に進捗値が表示される
- 作業セッション完了で完了数/集中時間が増える

### 検証
- 手動: API通信と画面反映
- 統合テスト: GET/POST APIのレスポンス確認

---

## Phase 4: ドメイン分離とルール確定（推奨）

### 目的
- 状態遷移ロジックを純粋関数化し、長期保守しやすくする。

### タスク
1. domain/models.py作成
- SessionProgressデータ構造

2. domain/timer_rules.py作成
- reduce_timer_state(current_state, event, settings)
- 4セッションごとにlong_breakへ遷移

3. services/progress_service.py作成
- 記録追加と当日集計の責務を集約

4. routes/api.pyを薄くする
- ルートは入力検証とHTTP変換のみ

### 完了条件
- 状態遷移の主ロジックがtimer_rulesに集約
- APIルートでビジネスロジックを直接持たない

### 検証
- timer_rules単体テストで遷移を網羅
- progress_service単体テストで集計整合を確認

---

## Phase 5: バリデーションと永続化（推奨）

### 目的
- 不正入力を防ぎ、保存先を差し替え可能にする。

### タスク
1. Repository抽象
- repositories/base.pyにIProgressRepository定義
- memory_repo.pyを実装

2. SQLite実装
- sqlite_repo.pyで当日集計の保存/取得
- create_app時に環境別でRepository選択

3. API入力バリデーション
- modeはworkのみ受け付ける（MVP方針）または許可モードを明示
- duration_secondsの範囲検証（負数、過大値を拒否）

### 完了条件
- 開発はMemory、本番想定はSQLiteで動作可能
- 不正入力で400を返せる

### 検証
- 異常系APIテスト（mode不正、duration異常）
- Repository差し替え時の回帰確認

---

## Phase 6: テスト整備と品質仕上げ（推奨）

### 目的
- 主要ロジックを自動テストで保護し、変更に強い状態にする。

### タスク
1. バックエンド単体テスト
- timer_rules.py: 境界値、遷移、長休憩ルール
- progress_service.py: 加算、日次集計、異常系

2. バックエンド統合テスト
- Flask test clientでGET /, GET/POST API

3. フロント単体/DOMテスト
- timer_engine.js（Vitest）
- timer_view.js（jsdom）

4. 最終リファクタ
- 重複除去、命名統一、軽量ドキュメント更新

### 完了条件
- 必須機能に対するテストが通る
- 主要バグが再発しない最低限の回帰網がある

### 検証
- テスト一括実行
- 手動スモークテスト（開始→完了→進捗反映）

---

## 3. 実装順の優先度（機能一覧との対応）

1. 最優先（Phase 1-3）
- App Factory
- Blueprint分割
- タイマーUI（表示/開始/一時停止/再開/リセット/円形進捗）
- GET today / POST completeのAPI連携
- 今日の進捗カード反映

2. 次点（Phase 4-5）
- 4セッションごとの長休憩
- timer_rules/ProgressService分離
- 入力バリデーション
- Repository抽象とSQLite

3. 仕上げ（Phase 6）
- 単体・統合テスト
- フロントのロジック/DOMテスト

---

## 4. 1イテレーション運用例（おすすめ）

1. 設計確認（30分）
- そのフェーズで変更する公開インターフェースだけ先に決める

2. 実装（半日〜1日）
- 小タスクを順に実装し、動作確認まで行う

3. テスト追加（1-2時間）
- 実装した挙動に対応するテストを同時に追加

4. レビュー/調整（30-60分）
- 命名・責務分離・例外処理を最終調整

このサイクルをフェーズごとに回すと、途中で仕様変更があっても影響範囲を限定しやすくなります。

---

## 5. 初回着手の具体的なおすすめ

最初の着手はPhase 1の以下3点に限定すると進めやすいです。

1. create_app()とconfig.pyの導入
2. page/api Blueprint雛形作成
3. index.html最小表示と設定値埋め込み

ここまで完了したら、Phase 2のタイマーMVPへ進むのが最も手戻りが少ない順序です。

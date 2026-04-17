# Pomodoro Timer Webアプリ アーキテクチャ案

## 1. 目的と前提

- 目的: 添付UIモックに沿った、シンプルで拡張可能なポモドーロタイマーWebアプリを構築する。
- 技術: Flask + HTML/CSS/JavaScript（サーバーサイドレンダリング中心）
- 初期機能:
  - タイマー表示（作業/休憩）
  - 開始・一時停止・リセット
  - セッション完了カウント
  - 集中時間（当日）表示
- 非機能要件:
  - ユニットテストしやすい責務分離
  - 将来的な機能追加（設定、履歴、認証）に耐える構造

---

## 2. 推奨アーキテクチャ（レイヤ分離）

### 2.1 全体方針

- Flaskは「画面配信とAPIエンドポイント」に責務を限定する。
- タイマー進行や状態遷移は、できるだけ純粋関数（Pure Function）で実装する。
- フロントエンドは、UI操作層とタイマー計算ロジック層を分離する。
- 永続化（当日実績の保存）は Repository 抽象を介し、実装を差し替え可能にする。

### 2.2 バックエンド構成（Flask）

```text
1.pomodoro/
  app/
    __init__.py              # app factory
    config.py                # 設定（各種秒数、SECRET_KEY、ENV）
    routes/
      page.py                # HTML返却ルート
      api.py                 # JSON APIルート
    services/
      progress_service.py    # 実績集計・取得
    domain/
      models.py              # SessionProgressなどのデータ構造
      timer_rules.py         # 状態遷移ルール（純粋関数）
    repositories/
      base.py                # IProgressRepository（抽象）
      memory_repo.py         # 開発用In-Memory
      sqlite_repo.py         # 本番想定SQLite
  templates/
    index.html
  static/
    css/
      style.css
    js/
      app.js                 # 初期化
      timer_engine.js        # カウントダウン・状態遷移
      timer_view.js          # DOM更新
      api_client.js          # fetchラッパー
  tests/
    unit/
    integration/
  run.py
```

### 2.3 フロントエンド構成（責務）

- timer_engine.js
  - 残り時間計算、モード切替（work/break）、完了判定。
  - Date.now() や setInterval を直接使わない構造にし、Clockインターフェースを受け取る。
  - こうすることで時間依存ロジックを容易にユニットテスト可能。
- timer_view.js
  - 円形プログレスや時間テキスト、ボタン状態を更新。
  - 計算ロジックを持たず、描画に専念。
- api_client.js
  - /api/progress などとの通信を担当。
  - fetchをここに閉じ込めることでモックしやすい。

---

## 3. 画面/API設計案

### 3.1 画面ルート

- GET /
  - index.html を返す。
  - 初期表示に必要な設定値（25分、5分など）を埋め込み可能。

### 3.2 API（最小）

- GET /api/progress/today
  - 返却: `{ completed_sessions: number, focused_seconds: number }`
- POST /api/progress/complete
  - 入力: `{ mode: "work", duration_seconds: 1500 }`
  - タイマー1セッション完了時に実績加算。
- POST /api/progress/reset-today（任意）
  - 当日実績のリセット（開発・デバッグ用）

補足:
- MVPでは「タイマー進行」はクライアント側で管理し、完了時のみサーバーへ通知。
- 将来、複数端末同期が必要になればサーバー主導へ拡張。

---

## 4. 状態遷移モデル（テスト対象の核）

状態を明示したステートマシンとして設計すると不具合を防ぎやすい。

- mode: `work | short_break | long_break`
- run_state: `idle | running | paused`
- events:
  - START
  - PAUSE
  - RESUME
  - TICK(elapsed_ms)
  - COMPLETE
  - RESET

純粋関数 `reduce_timer_state(current_state, event, settings)` を中心に実装し、
UIはこの関数の結果を描画するだけにするとユニットテストが容易。

---

## 5. ユニットテストしやすさの観点での改善提案

現状（app.py 単体）から以下を追加・改善すると、テスト容易性が大幅に向上する。

### 5.1 Flask App Factoryの導入（必須）

- `create_app(config_object=None)` でアプリ生成。
- テスト時は `TestingConfig` を注入し、依存（DB/Repository）を差し替える。

効果:
- テストごとに独立したアプリを起動でき、状態汚染を防げる。

### 5.2 Repository抽象の導入（必須）

- `IProgressRepository` を定義し、実装を `Memory` と `SQLite` で分離。
- サービス層は抽象に依存、具象には依存しない。

効果:
- ユニットテストでインメモリ実装を使い高速化。
- DB依存のない純粋なサービステストが可能。

### 5.3 サービス層の導入（推奨）

- `ProgressService` に「当日集計」「完了記録」ロジックを集約。
- ルートは入力検証とHTTP入出力だけ担当。

効果:
- Flaskコンテキスト不要のユニットテスト対象を増やせる。

### 5.4 フロントのタイマーロジック分離（必須）

- DOM操作コードとタイマー計算コードを分離。
- 時間取得を抽象化（clock.now()）。

効果:
- setInterval依存の不安定なテストを減らせる。
- 境界値（残り1秒、0秒、切替瞬間）の再現が容易。

### 5.5 入出力バリデーション（推奨）

- API入力（duration_seconds など）をスキーマで検証。
- 不正値（負数・過大値・mode不正）への挙動を固定。

効果:
- バグ混入点を早期に遮断。
- テストケースを明確化できる。

---

## 6. テスト戦略

### 6.1 バックエンド

- Unit Test（最優先）
  - `timer_rules.py` の状態遷移テスト
  - `progress_service.py` の集計・加算テスト
  - 異常系（不正パラメータ）
- Integration Test
  - Flask test clientで `GET /`, `GET/POST /api/...` を検証
  - JSONスキーマ、HTTPステータス、永続化反映を確認

推奨ツール:
- pytest
- pytest-mock

### 6.2 フロントエンド

- Unit Test
  - `timer_engine.js` の状態遷移・時間計算
- DOM Test
  - `timer_view.js` の描画反映（テキスト、クラス、進捗率）

推奨ツール:
- Vitest（または Jest）
- jsdom

### 6.3 E2E（必要に応じて）

- Playwright で主要フローを1〜2本
  - 開始→完了→実績反映

---

## 7. UIモック反映の実装ポイント

- 円形プログレス:
  - CSS conic-gradient または SVG circle で実装。
  - 進捗率は `elapsed / total` から算出。
- モード表示:
  - `作業中` / `休憩中` を状態に応じて切替。
- KPIカード:
  - `完了` と `集中時間` は API から取得して描画。
- レスポンシブ:
  - モックの縦長レイアウトを基準に、モバイル優先で設計。

---

## 8. 実装フェーズ案

1. 土台作成
   - App Factory
   - Blueprint分割（page/api）
   - テンプレートと静的ファイル配置
2. フロントMVP
   - タイマー表示
   - 開始/一時停止/リセット
   - 円形プログレス
3. バックエンド連携
   - 完了時に `/api/progress/complete` 送信
   - `/api/progress/today` でKPI反映
4. テスト追加
   - timer_rules / progress_service のユニットテスト
   - API統合テスト
5. 改善
   - 設定画面（作業時間、休憩時間）
   - 長休憩ルール（4セッションごと）

---

## 9. このプロジェクトに対する最小改善サマリ

- 必須:
  - app.py単体構成から App Factory + Blueprint + Service + Repository へ分割
  - フロントを timer_engine と timer_view に分割
- 推奨:
  - API入力バリデーション
  - pytest + Vitest の二層テスト

この構成なら、UIモックの再現と将来拡張の両方に対応しつつ、ユニットテストしやすい設計を実現できる。

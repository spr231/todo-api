# todo-api

名前の通りのアプリです

## 使用技術

Python / Flask / SQLite / gunicorn / nginx / systemd

## 構成

クライアント → nginx(80番) → gunicorn(-b 127.0.0.1:8000番) → Flask → SQLite


## ディレクトリ

- `app.py`：アプリ本体
- `test_app.py`：アプリ本体のテストコード
- `deploy/`：サーバー関連の情報
- `scripts/`：ログ集計のスクリプト

## セットアップ

1. `python3 -m venv venv`
2. `source venv/bin/activate`
3. `pip install -r requirements.txt`

## 起動（開発用）

`flask --app app run`

## テスト

`python -m pytest -v`

## API

| メソッド | パス | 説明 | 成功時 |
|---|---|---|---|
| GET | `/health` | 死活管理 | 200 |
| GET | `/todos` | 一覧（?done=true で絞り込み） | 200 |
| GET | `/todos/<id>`| 1件取得 | 200 |
| POST | `/todos `| TODOを登録 | 201 |
| PUT | `/todos/<id>` | 更新 | 200 |
| DELETE | `/todos/<id>` | 削除 | 204 |

エラー：titleが空は400、存在しないIDは404

## 本番に近い構成での動かし方

1. `deploy/` のnginx設定とsystemdの設定を所定の場所に置く
2. `sudo systemctl enable --now todo-api`
3. `journalctl -u todo-api` でログ確認

## ログ集計

`sudo ./scripts/log_summary.sh`：nginxのアクセスログから、ステータスコードごとの件数を多い順に表示


## LocalStack + Terraform（ローカルでAWS体験）

本物のAWSは使わず、LocalStack（AWSのエミュレータ）にS3バケットを作る。

### 手順
1. `infra/.env` に `LOCALSTACK_AUTH_TOKEN` を書く（Hobby無料アカウント、Gitには入れない）
2. LocalStack起動: `cd infra && docker compose up -d`
3. Terraform実行: `terraform init` → `terraform plan` → `terraform apply`

### 学んだこと
- Terraformはインフラをコードで管理するツール。Localstackを使うとローカル環境なので課金を気にせずに練習できる
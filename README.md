# AI FAQ チャットボット

RAG（Retrieval-Augmented Generation）を使用した日本語対応のFAQチャットボットです。

## 機能

- ✅ **RAG検索**: FAQデータをベクトル検索して関連情報を取得
- ✅ **ストリーミング応答**: Google Gemini APIを使用したリアルタイム応答
- ✅ **日本語対応**: 日本語の埋め込みモデル（multilingual-e5-small）を使用
- ✅ **モダンUI**: React + TailwindCSSによる美しいチャットインターフェース
- ✅ **会話履歴**: セッション内での会話コンテキスト保持

## 技術スタック

### バックエンド
- **FastAPI**: Python製の高速APIフレームワーク
- **Google Gemini API**: Gemini 1.5 Flashによる応答生成（無料枠が大きい）
- **FAISS**: 高速ベクトル類似度検索
- **Sentence Transformers**: 多言語対応の埋め込みモデル

### フロントエンド
- **React 18**: UIライブラリ
- **Vite**: 高速ビルドツール
- **TailwindCSS**: ユーティリティファーストCSSフレームワーク
- **Lucide React**: アイコンライブラリ

## セットアップ

### 前提条件

- Python 3.9以上
- Node.js 18以上
- Google APIキー（Gemini APIの無料枠でテスト可能）

### 1. Google APIキーの取得

1. [Google AI Studio](https://aistudio.google.com/app/apikey)にアクセス
2. Googleアカウントでログイン
3. "Create API Key"をクリック
4. キーをコピー（後で使用）

**Gemini API無料枠**:
- 1分あたり15リクエスト
- 1日あたり1,500リクエスト
- 1ヶ月あたり100万トークン（入力）

### 2. バックエンドのセットアップ

```powershell
# プロジェクトディレクトリに移動
cd C:\Users\yamas\CascadeProjects\ai-chatbot-faq\backend

# 仮想環境を作成
python -m venv venv

# 仮想環境を有効化
.\venv\Scripts\Activate.ps1

# 依存関係をインストール
pip install -r requirements.txt

# 環境変数ファイルを作成
copy .env.example .env

# .envファイルを編集してAPIキーを設定
# GOOGLE_API_KEY=your_actual_api_key_here
notepad .env
```

### 3. FAQデータの初期化

```powershell
# FAQデータをベクトルDBに登録（初回のみ）
python init_faq.py
```

このコマンドで15件のサンプルFAQがベクトルDBに登録されます。

### 4. バックエンドの起動

```powershell
# FastAPIサーバーを起動
python main.py
```

サーバーは http://localhost:8000 で起動します。

### 5. フロントエンドのセットアップ

新しいターミナルを開いて：

```powershell
# フロントエンドディレクトリに移動
cd C:\Users\yamas\CascadeProjects\ai-chatbot-faq\frontend

# 依存関係をインストール
npm install

# 開発サーバーを起動
npm run dev
```

フロントエンドは http://localhost:5173 で起動します。

### 6. ブラウザでアクセス

http://localhost:5173 をブラウザで開いてチャットボットを使用できます。

## 使い方

### 基本的な質問

サンプルFAQに含まれる質問例：

- 「営業時間は何時から何時までですか？」
- 「配送料はいくらですか？」
- 「返品はできますか？」
- 「支払い方法を教えて」
- 「ポイントの有効期限は？」

### 独自のFAQを追加

`backend/sample_faq.json` を編集して、独自のFAQを追加できます：

```json
[
  {
    "question": "新しい質問",
    "answer": "新しい回答",
    "category": "カテゴリ名"
  }
]
```

編集後、再度 `python init_faq.py` を実行してください。

### API経由でFAQを追加

```powershell
# PowerShellでAPIを使用してFAQを追加
$body = @(
  @{
    question = "新しい質問"
    answer = "新しい回答"
    category = "カテゴリ"
  }
) | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/faq/upload" -Method POST -Body $body -ContentType "application/json"
```

## プロジェクト構造

```
ai-chatbot-faq/
├── backend/
│   ├── main.py              # FastAPI メインアプリケーション
│   ├── rag_system.py        # RAGシステム（ベクトル検索）
│   ├── init_faq.py          # FAQ初期化スクリプト
│   ├── requirements.txt     # Python依存関係
│   ├── .env.example         # 環境変数テンプレート
│   ├── sample_faq.json      # サンプルFAQデータ
│   └── faq_data.json        # ベクトルDB用データ（自動生成）
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # メインReactコンポーネント
│   │   ├── main.jsx         # エントリーポイント
│   │   ├── index.css        # グローバルスタイル
│   │   └── lib/
│   │       └── utils.js     # ユーティリティ関数
│   ├── package.json         # Node.js依存関係
│   ├── vite.config.js       # Vite設定
│   ├── tailwind.config.js   # TailwindCSS設定
│   └── index.html           # HTMLテンプレート
└── README.md                # このファイル
```

## トラブルシューティング

### Gemini APIエラー

**エラー**: `google.api_core.exceptions.PermissionDenied` または `401 Unauthorized`

**解決策**: 
1. `.env` ファイルのAPIキーが正しいか確認
2. [Google AI Studio](https://aistudio.google.com/app/apikey)でAPIキーが有効か確認
3. Gemini APIが有効化されているか確認

### モデルダウンロードに時間がかかる

初回起動時、`multilingual-e5-small` モデル（約400MB）がダウンロードされます。
インターネット接続を確認し、完了まで待ってください。

### ポートが使用中

**エラー**: `Address already in use`

**解決策**: 
```powershell
# 使用中のポートを確認
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# プロセスを終了（PIDを確認後）
taskkill /PID <PID> /F
```

## コスト管理

### Gemini API無料枠

**Gemini 1.5 Flash（無料枠）**:
- リクエスト制限: 15 RPM、日て1,500リクエスト
- トークン制限: 月100万トークン（入力）
- **完全無料**（クレジットカード不要）

**OpenAIとの比較**:
- OpenAI: $5無料クレジット（3ヶ月限定）
- Gemini: 完全無料、無期限

### コスト削減のヒント

1. **キャッシュ**: 同じ質問への応答をキャッシュ
2. **RAG活用**: FAQ検索でLLM呼び出しを減らす
3. **ローカルLLM**: Ollamaなどのローカルモデルに切り替え

## カスタマイズ

### UIのカスタマイズ

`frontend/tailwind.config.js` でカラーテーマを変更：

```javascript
colors: {
  primary: {
    500: '#your-color',
    // ...
  }
}
```

### システムプロンプトの変更

`backend/main.py` の `generate_stream` 関数内のシステムメッセージを編集：

```python
system_message = {
    "role": "system",
    "content": "あなたのカスタムプロンプト"
}
```

### 検索結果数の調整

`backend/main.py` の `top_k` パラメータを変更：

```python
search_results = rag_system.search(last_user_message, top_k=5)  # デフォルト: 3
```

## 今後の拡張案

- [ ] ユーザー認証・セッション管理
- [ ] 会話履歴の永続化（データベース）
- [ ] PDFファイルアップロード対応
- [ ] 多言語対応（英語、中国語など）
- [ ] フィードバック機能（回答の評価）
- [ ] 管理画面（FAQ編集、分析）
- [ ] デプロイ（Render、Fly.io、Vercel）

## ライセンス

MIT License

## サポート

問題が発生した場合は、以下を確認してください：

1. Python、Node.jsのバージョン
2. `.env` ファイルの設定
3. ファイアウォール/セキュリティソフトの設定
4. ポートの競合

---

**作成日**: 2025-10-04
**バージョン**: 1.0.0

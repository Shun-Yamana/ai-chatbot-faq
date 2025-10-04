import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import json
import os
from typing import List, Dict

class RAGSystem:
    def __init__(self, model_name: str = "intfloat/multilingual-e5-small"):
        """
        RAGシステムの初期化
        multilingual-e5-small: 日本語対応の軽量埋め込みモデル
        """
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self.data_file = "faq_data.json"
        
        # 既存データの読み込み
        self.load_data()
    
    def add_documents(self, documents: List[Dict]):
        """ドキュメントをベクトルDBに追加"""
        if not documents:
            return
        
        texts = []
        for doc in documents:
            # question と answer を結合してテキスト化
            if isinstance(doc, dict):
                text = f"質問: {doc.get('question', '')} 回答: {doc.get('answer', '')}"
                texts.append(text)
                self.documents.append(doc)
            else:
                texts.append(str(doc))
                self.documents.append({"content": str(doc)})
        
        # 埋め込みベクトルを生成
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        
        # FAISSインデックスに追加
        self.index.add(embeddings.astype('float32'))
        
        # データを保存
        self.save_data()
        
        print(f"Added {len(documents)} documents. Total: {len(self.documents)}")
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """クエリに対して類似ドキュメントを検索"""
        if len(self.documents) == 0:
            return []
        
        # クエリの埋め込みベクトルを生成
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # FAISS検索
        top_k = min(top_k, len(self.documents))
        distances, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # 結果を整形
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['score'] = float(distances[0][i])
                results.append(doc)
        
        return results
    
    def save_data(self):
        """ドキュメントデータをJSONファイルに保存"""
        data = {
            "documents": self.documents
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_data(self):
        """保存されたデータを読み込み"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    documents = data.get("documents", [])
                    if documents:
                        # インデックスを再構築
                        self.documents = []
                        self.index = faiss.IndexFlatL2(self.dimension)
                        self.add_documents(documents)
                        print(f"Loaded {len(documents)} documents from {self.data_file}")
            except Exception as e:
                print(f"Error loading data: {e}")
    
    def clear(self):
        """全データをクリア"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        if os.path.exists(self.data_file):
            os.remove(self.data_file)

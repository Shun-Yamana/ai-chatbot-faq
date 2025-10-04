"""
FAQ データを初期化するスクリプト
"""
import json
from rag_system import RAGSystem

def init_faq():
    print("Initializing FAQ system...")
    
    # RAGシステムを初期化
    rag = RAGSystem()
    
    # 既存データをクリア
    rag.clear()
    
    # サンプルFAQを読み込み
    with open('sample_faq.json', 'r', encoding='utf-8') as f:
        faqs = json.load(f)
    
    # FAQを追加
    rag.add_documents(faqs)
    
    print(f"\n✓ {len(faqs)} FAQs initialized successfully!")
    
    # テスト検索
    print("\n--- Test Search ---")
    test_query = "営業時間を教えて"
    results = rag.search(test_query, top_k=3)
    print(f"\nQuery: {test_query}")
    print(f"Results: {len(results)} found\n")
    for i, result in enumerate(results, 1):
        print(f"{i}. Q: {result.get('question', 'N/A')}")
        print(f"   A: {result.get('answer', 'N/A')}")
        print(f"   Score: {result.get('score', 0):.4f}\n")

if __name__ == "__main__":
    init_faq()

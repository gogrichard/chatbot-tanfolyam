import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.document_processor import DocumentProcessor
from src.embeddings import EmbeddingService
from src.vector_store import VectorStore
from dotenv import load_dotenv

load_dotenv()


def main():
    print("=" * 60)
    print("DOKUMENTUM FELDOLGOZÁS ÉS INDEXELÉS")
    print("=" * 60)
    
    # Check for PDF file
    pdf_path = "1. TRACE II - Driving-Resting Times Enforcement Guidance HU.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"\n❌ HIBA: A PDF fájl nem található: {pdf_path}")
        print("Helyezd el a PDF-et a projekt gyökérkönyvtárába!")
        return
    
    print(f"\n✓ PDF fájl megtalálva: {pdf_path}")
    
    # Initialize services
    print("\n1. Inicializálás...")
    processor = DocumentProcessor(chunk_size=500, chunk_overlap=50)
    embedding_service = EmbeddingService()
    vector_store = VectorStore()
    
    # Process document
    print("\n2. Dokumentum feldolgozása...")
    chunks = processor.process_document(pdf_path)
    
    if not chunks:
        print("❌ Nem sikerült chunkolni a dokumentumot!")
        return
    
    print(f"\n✓ Létrehozva {len(chunks)} chunk")
    print(f"  - Átlagos méret: {sum(c['tokens'] for c in chunks) / len(chunks):.0f} token")
    print(f"  - Legnagyobb chunk: {max(c['tokens'] for c in chunks)} token")
    print(f"  - Legkisebb chunk: {min(c['tokens'] for c in chunks)} token")
    
    # Generate embeddings
    print("\n3. Embedding generálás...")
    texts = [chunk['text'] for chunk in chunks]
    embeddings = embedding_service.generate_embeddings_batch(texts, batch_size=50)
    
    print(f"\n✓ Generálva {len(embeddings)} embedding")
    print(f"  - Dimenzió: {len(embeddings[0])}")
    
    # Create collection and insert
    print("\n4. Vektor adatbázis létrehozása...")
    vector_store.create_collection(vector_size=len(embeddings[0]))
    
    print("\n5. Dokumentumok beszúrása...")
    vector_store.insert_documents(chunks, embeddings)
    
    # Verify
    info = vector_store.get_collection_info()
    print("\n" + "=" * 60)
    print("✅ SIKERES FELDOLGOZÁS!")
    print("=" * 60)
    print(f"  - Dokumentumok száma: {info['points_count']}")
    print(f"  - Vektorok száma: {info['vectors_count']}")
    print(f"  - Státusz: {info['status']}")
    print("\nMost elindíthatod az alkalmazást: python app.py")
    print("=" * 60)


if __name__ == '__main__':
    main()

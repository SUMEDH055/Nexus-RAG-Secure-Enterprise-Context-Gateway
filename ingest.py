import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

def main():
    print("🚀 Starting Enterprise Multi-Document Ingestion into Vector DB...")
    
    docs_dir = "documents"
    if not os.path.exists(docs_dir):
        print(f"❌ Error: The directory '{docs_dir}' does not exist.")
        return

    # 1. Dynamically find and load all .txt files in the folder
    all_chunks = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    
    print(f"🔍 Scanning '{docs_dir}' folder for knowledge files...")
    for filename in os.listdir(docs_dir):
        if filename.endswith(".txt"):
            doc_path = os.path.join(docs_dir, filename)
            print(f"📄 Processing: {filename}")
            
            try:
                loader = TextLoader(doc_path, encoding="utf-8")
                documents = loader.load()
                
                # Split this specific document into chunks
                file_chunks = text_splitter.split_documents(documents)
                all_chunks.extend(file_chunks)
            except Exception as e:
                print(f"⚠️ Warning: Could not process {filename}. Error: {e}")

    # Check if we successfully gathered any data
    print(f"\n📊 Total chunks extracted across all files: {len(all_chunks)}")
    if len(all_chunks) == 0:
        print("❌ Error: No text chunks were generated. Check if your files contain text.")
        return
    
    # 2. Initialize the local embedding model
    print("🧠 Loading Local Embedding Model (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # 3. Save chunks into Chroma Vector Database
    print("💾 Saving embeddings to local ChromaDB database...")
    db_directory = "chroma_db"
    
    db = Chroma.from_documents(
        documents=all_chunks, 
        embedding=embeddings, 
        persist_directory=db_directory
    )
    
    print("✅ Ingestion complete! All enterprise files are now searchable in 'chroma_db'.")

if __name__ == "__main__":
    main()
import streamlit as st
import chromadb

st.set_page_config(page_title="ChromaDB Viewer Local", layout="wide")
st.title("🗂️ Trình Xem Dữ Liệu ChromaDB Cục Bộ")

DB_PATH = r"C:\NewPro\rag-local\chroma_db"

@st.cache_resource
def get_chroma_client():
    return chromadb.PersistentClient(path=DB_PATH)

try:
    client = get_chroma_client()
    collections = client.list_collections()

    if not collections:
        st.warning("Không tìm thấy Collection nào trong thư mục DB này.")
    else:
        col_names = [c.name for c in collections]
        selected_col = st.sidebar.selectbox("Chọn Collection:", col_names)

        collection = client.get_collection(selected_col)
        total_records = collection.count()

        st.metric(label="Tổng số bản ghi (Vectors)", value=total_records)
        limit = st.slider("Số lượng bản ghi muốn xem:", 1, 100, 10)

        if total_records > 0:
            # ĐÃ SỬA: Loại bỏ 'ids' ra khỏi danh sách include
            data = collection.get(limit=limit, include=["documents", "metadatas"])
            st.subheader(f"Dữ liệu trong Collection: {selected_col}")
            for i in range(len(data['ids'])):
                with st.expander(f"🆔 ID: {data['ids'][i]}"):
                    st.markdown("**📄 Văn bản (Document):**")
                    if data['documents'] and i < len(data['documents']):
                        st.write(data['documents'][i])
                    else:
                        st.write("Không có dữ liệu văn bản.")
                    
                    st.markdown("**🏷️ Metadata:**")
                    if data['metadatas'] and i < len(data['metadatas']):
                        st.json(data['metadatas'][i])
                    else:
                        st.json({})
        else:
            st.info("Collection này hiện đang trống.")
except Exception as e:
    st.error(f"Lỗi khi đọc ChromaDB: {e}")

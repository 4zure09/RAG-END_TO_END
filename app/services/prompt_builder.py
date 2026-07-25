# app/services/prompt_builder.py

class PromptBuilder:

    def build(self, question, documents):

        context = "\n\n".join(documents)

        return f"""
Bạn là trợ lý AI.

Chỉ trả lời dựa trên Context.

Nếu Context không có câu trả lời thì nói:
"Tôi không tìm thấy thông tin."

Context:

{context}

Question:

{question}

Answer:
"""
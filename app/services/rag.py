from app.services.llm import LLMService
from app.services.prompt_builder import PromptBuilder
from app.services.retriever import RetrieverService

class RAGService:

    def __init__(self):

        self.retriever = RetrieverService()
        self.builder = PromptBuilder()
        self.llm = LLMService()

    def ask(self, question):

        docs = self.retriever.search(question)

        if len(docs) == 0:

            return "Không tìm thấy thông tin."

        context = [

            d["document"]

            for d in docs

        ]

        prompt = self.builder.build(

            question,

            context

        )

        return self.llm.ask(prompt)
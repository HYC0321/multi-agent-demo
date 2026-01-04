BASE_URL="" 
TOKEN=""
MODEL_NAME=""


from langchain.chat_models import init_chat_model


model = init_chat_model(
    model=MODEL_NAME,
    model_provider="openai", 
    base_url=BASE_URL,
    api_key=TOKEN,
    temperature=0,
)


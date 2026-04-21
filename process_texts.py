import os
import json
from openai import OpenAI

# Configuração do cliente OpenAI-compatible (Manus pré-configurado)
client = OpenAI()

def process_text(text_content, model_name, task_type):
    """
    Traduz ou resume o texto usando o modelo especificado.
    """
    if task_type == "translate":
        prompt = f"Traduza o seguinte texto para o português brasileiro, mantendo o tom original:\n\n{text_content}"
    else:
        prompt = f"Resuma o seguinte texto em português brasileiro, destacando os pontos principais:\n\n{text_content}"
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "Você é um assistente especializado em tradução e síntese de textos clássicos e técnicos."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Erro ao processar com {model_name}: {str(e)}"

def main():
    texts = {
        "Base_Text_I": "Base_Text_I.txt",
        "Base_Text_II": "Base_Text_II.txt",
        "Base_Text_III": "Base_Text_III.txt",
        "Base_Text_IV": "Base_Text_IV.txt"
    }
    
    # Modelos para simular diferentes LLMs (usando os disponíveis via API compatível)
    models = ["gpt-4.1-mini", "gpt-4.1-nano", "gemini-2.5-flash"]
    
    results = {}
    
    for key, filename in texts.items():
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
            # Limitar o tamanho do texto para evitar estouro de contexto se necessário, 
            # mas os arquivos são pequenos (11KB a 95KB). 95KB ~ 20k tokens.
            if len(content) > 30000:
                content = content[:30000] + "\n... [Texto truncado para processamento] ..."
        
        results[key] = {}
        for model in models:
            print(f"Processando {key} com {model}...")
            translation = process_text(content, model, "translate")
            summary = process_text(content, model, "summary")
            results[key][model] = {
                "translation": translation,
                "summary": summary
            }
    
    with open('llm_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    print("Processamento concluído. Resultados salvos em llm_results.json")

if __name__ == "__main__":
    main()

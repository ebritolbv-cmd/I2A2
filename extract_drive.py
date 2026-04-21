import re
import sys

def extract_ids(html_file):
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # IDs do Google Drive costumam ter 33 caracteres e começam com 1
    # Vamos procurar por padrões de IDs de arquivos dentro de arrays JSON no HTML
    pattern = r'\\x22([a-zA-Z0-9_-]{28,40})\\x22,\\x5b\\x22[a-zA-Z0-9_-]+\\x22\\x5d,\\x22([^\\x22]+)\\x22'
    matches = re.findall(pattern, content)
    
    for file_id, name in matches:
        if any(text in name for text in ["Base Text I", "Base Text II", "Base Text III", "Base Text IV"]):
            print(f"Name: {name}, ID: {file_id}")

if __name__ == "__main__":
    extract_ids('drive_folder.html')

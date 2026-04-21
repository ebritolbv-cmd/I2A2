import re

def extract_all(html_file):
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Procurar por qualquer ID de 28 a 40 caracteres cercado por aspas ou escapes
    pattern = r'([a-zA-Z0-9_-]{28,40})'
    ids = re.findall(pattern, content)
    
    # Procurar por nomes de arquivos
    names = re.findall(r'Base Text [IV]+', content)
    
    print(f"IDs encontrados: {len(ids)}")
    print(f"Nomes encontrados: {names}")
    
    # Tentar encontrar a estrutura de dados onde eles estão associados
    # Geralmente é um array JSON no formato ["id",["parent_id"],"name",...]
    # No HTML do Drive, as aspas são escapadas como \x22
    assoc_pattern = r'\\x22([a-zA-Z0-9_-]{28,40})\\x22,\\x5b\\x22[a-zA-Z0-9_-]+\\x22\\x5d,\\x22([^\\x22]+)\\x22'
    matches = re.findall(assoc_pattern, content)
    for file_id, name in matches:
        print(f"ID: {file_id} -> Name: {name}")

if __name__ == "__main__":
    extract_all('drive_folder.html')

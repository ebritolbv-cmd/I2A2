import re

def extract_excel_id(html_file):
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Padrão para encontrar o ID seguido do nome do arquivo Excel
    # No HTML do Drive, o nome e o ID costumam aparecer próximos em estruturas JSON
    pattern = r'\\x22([a-zA-Z0-9_-]{28,40})\\x22,[^,]+,\\x22(Defective_Equipment_v2026-04-14\.xlsx)\\x22'
    match = re.search(pattern, content)
    
    if match:
        print(f"ID: {match.group(1)}")
        print(f"Name: {match.group(2)}")
    else:
        # Tentar uma busca mais genérica se a específica falhar
        print("Busca específica falhou. Tentando busca genérica...")
        # Procurar o nome do arquivo e ver o que tem antes dele
        name_pos = content.find('Defective_Equipment_v2026-04-14.xlsx')
        if name_pos != -1:
            snippet = content[max(0, name_pos-200):name_pos+100]
            print(f"Snippet encontrado: {snippet}")
            # Tentar extrair IDs do snippet
            ids = re.findall(r'([a-zA-Z0-9_-]{28,40})', snippet)
            print(f"IDs no snippet: {ids}")

if __name__ == "__main__":
    extract_excel_id('drive_folder.html')

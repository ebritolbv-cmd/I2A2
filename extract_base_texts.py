import re

def extract_base_texts(html_file):
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vamos procurar por "Base Text I.txt", "Base Text II.txt", etc. e o ID que vem antes
    # No HTML do Drive: \x22ID\x22,\x5b\x22PARENT_ID\x22\x5d,\x22FILENAME\x22
    # Ou \x22FILENAME\x22 seguido pelo ID em algum lugar
    
    # Tentativa 1: Procurar pelo nome do arquivo e ver se o ID está próximo
    for name in ["Base Text I.txt", "Base Text II.txt", "Base Text III.txt", "Base Text IV.txt"]:
        # Procurar o nome e o ID que vem logo antes dele
        pattern = r'\\x22([a-zA-Z0-9_-]{28,40})\\x22,\\x5b\\x22[a-zA-Z0-9_-]+\\x22\\x5d,\\x22' + re.escape(name)
        match = re.search(pattern, content)
        if match:
            print(f"{name}: {match.group(1)}")
        else:
            # Tentar sem o .txt
            name_no_ext = name.replace(".txt", "")
            pattern = r'\\x22([a-zA-Z0-9_-]{28,40})\\x22,\\x5b\\x22[a-zA-Z0-9_-]+\\x22\\x5d,\\x22' + re.escape(name_no_ext)
            match = re.search(pattern, content)
            if match:
                print(f"{name_no_ext}: {match.group(1)}")

if __name__ == "__main__":
    extract_base_texts('drive_folder.html')

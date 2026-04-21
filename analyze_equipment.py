import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from scipy.spatial.distance import mahalanobis, euclidean

def analyze():
    # 1. Carregar os dados
    try:
        df = pd.read_excel('Defective_Equipment_v2026-04-14.xlsx', engine='openpyxl')
    except Exception as e:
        # Se falhar o excel, tentar ler como CSV se for o caso ou reportar erro
        print(f"Erro ao carregar excel: {e}")
        return

    print("Estrutura dos Dados:")
    print(df.head())
    print("\nDimensões:", df.shape)

    # Assumindo que a primeira coluna são os sensores e as outras os equipamentos V01-V09
    # Se a primeira coluna não for numérica, vamos removê-la para o cálculo
    data = df.iloc[:, 1:].values # Sensores nas linhas, Equipamentos nas colunas
    equipments = df.columns[1:]
    sensors = df.iloc[:, 0].values

    # Transpor para ter Equipamentos nas linhas (observações) e Sensores nas colunas (variáveis)
    X = data.T 
    
    # 2. Análise Exploratória
    stats = pd.DataFrame(X, index=equipments).T.describe()
    print("\nEstatísticas Descritivas por Equipamento:")
    print(stats)

    # 3. Métodos de Detecção de Anomalias

    # Método 1: Z-Score (Padronização por sensor)
    # Para cada sensor (coluna de X), calculamos o z-score de cada equipamento
    X_mean = X.mean(axis=0)
    X_std = X.std(axis=0)
    Z = (X - X_mean) / X_std
    z_score_sum = np.abs(Z).sum(axis=1)
    
    # Método 2: Distância Euclidiana para o "Equipamento Médio"
    mean_vector = X.mean(axis=0)
    distances = [euclidean(row, mean_vector) for row in X]

    # Método 3: PCA (Análise de Componentes Principais)
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(Z) # Usar dados padronizados
    
    # Resultados Consolidados
    results = pd.DataFrame({
        'Equipamento': equipments,
        'Soma_Abs_ZScore': z_score_sum,
        'Distancia_Euclidiana': distances,
        'PCA_Dim1': X_pca[:, 0],
        'PCA_Dim2': X_pca[:, 1]
    })
    
    print("\nResultados dos Métodos:")
    print(results.sort_values(by='Soma_Abs_ZScore', ascending=False))

    # Visualização
    plt.figure(figsize=(12, 5))
    
    # Plot PCA
    plt.subplot(1, 2, 1)
    plt.scatter(X_pca[:, 0], X_pca[:, 1], s=100)
    for i, txt in enumerate(equipments):
        plt.annotate(txt, (X_pca[i, 0], X_pca[i, 1]))
    plt.title('Análise de Componentes Principais (PCA)')
    plt.xlabel('PC1')
    plt.ylabel('PC2')

    # Plot Distâncias
    plt.subplot(1, 2, 2)
    sns.barplot(x='Equipamento', y='Distancia_Euclidiana', data=results)
    plt.title('Distância Euclidiana para a Média')
    
    plt.tight_layout()
    plt.savefig('equipment_analysis.png')
    print("\nGráfico salvo em equipment_analysis.png")

    # Identificação do Defeituoso (convergência)
    defective = results.loc[results['Distancia_Euclidiana'].idxmax(), 'Equipamento']
    print(f"\nConclusão Preliminar: O equipamento possivelmente defeituoso é o {defective}")

if __name__ == "__main__":
    analyze()

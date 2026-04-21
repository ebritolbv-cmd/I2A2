import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from scipy.spatial.distance import euclidean, mahalanobis

def run_analysis():
    # 1. Carregar dados
    df = pd.read_excel('Defective_Equipment_v2026-04-14.xlsx', engine='openpyxl')
    
    # Extrair apenas os valores numéricos (colunas V1 a V9)
    # Assumindo que a primeira coluna é descritiva (sensores)
    equipments = [col for col in df.columns if col.startswith('V')]
    data = df[equipments].values.T # Transpor para ter Equipamentos como linhas
    
    # 2. Padronização (Z-Score por sensor)
    # sensor_means = data.mean(axis=0)
    # sensor_stds = data.std(axis=0)
    # z_scores = (data - sensor_means) / sensor_stds
    
    # Vamos usar uma abordagem mais robusta: 
    # Para cada sensor, calcular o desvio de cada equipamento em relação à mediana dos outros
    anomalies = np.zeros(len(equipments))
    for i in range(data.shape[1]): # para cada sensor
        sensor_vals = data[:, i]
        median = np.median(sensor_vals)
        mad = np.median(np.abs(sensor_vals - median)) # Median Absolute Deviation
        if mad > 0:
            scores = np.abs(sensor_vals - median) / mad
            anomalies += scores
            
    # 3. PCA para visualização de clusters
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(data)
    
    # 4. Distância Euclidiana para o "Equipamento Médio"
    centroid = data.mean(axis=0)
    distances = [euclidean(row, centroid) for row in data]
    
    # Consolidação dos Resultados
    results = pd.DataFrame({
        'Equipamento': equipments,
        'Anomaly_Score_MAD': anomalies,
        'Euclidean_Distance': distances,
        'PCA_x': pca_result[:, 0],
        'PCA_y': pca_result[:, 1]
    })
    
    # Normalizar scores para comparação
    results['Score_Final'] = (results['Anomaly_Score_MAD'] / results['Anomaly_Score_MAD'].max() + 
                             results['Euclidean_Distance'] / results['Euclidean_Distance'].max())
    
    results = results.sort_values(by='Score_Final', ascending=False)
    print("Resultados da Análise:")
    print(results)
    
    # 5. Visualização
    plt.figure(figsize=(15, 5))
    
    # Plot 1: PCA
    plt.subplot(1, 2, 1)
    plt.scatter(pca_result[:, 0], pca_result[:, 1], s=100, c='blue', alpha=0.6)
    for i, txt in enumerate(equipments):
        plt.annotate(txt, (pca_result[i, 0], pca_result[i, 1]), fontsize=12)
    plt.title('Mapa de Equipamentos (PCA)')
    plt.grid(True, linestyle='--', alpha=0.7)
    
    # Plot 2: Anomaly Score
    plt.subplot(1, 2, 2)
    sns.barplot(x='Equipamento', y='Score_Final', data=results, palette='viridis')
    plt.title('Score de Anomalia Consolidado')
    
    plt.tight_layout()
    plt.savefig('final_detection_plot.png')
    
    defective = results.iloc[0]['Equipamento']
    print(f"\nO EQUIPAMENTO DEFEITUOSO IDENTIFICADO É: {defective}")

if __name__ == "__main__":
    run_analysis()

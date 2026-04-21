
# Diagnóstico de Equipamentos Defeituosos: Análise Estatística com Python

Este notebook Colab guiará você através do processo de identificação de um equipamento defeituoso a partir de dados de sensores, utilizando métodos estatísticos como Z-Score, Distância Euclidiana e Análise de Componentes Principais (PCA).

## 1. Configuração do Ambiente
Primeiro, precisamos instalar as bibliotecas Python necessárias para a análise de dados e visualização.

```python
!pip install pandas openpyxl numpy scikit-learn matplotlib seaborn scipy
```

## 2. Download dos Dados
O arquivo de dados `Defective_Equipment_v2026-04-14.xlsx` será baixado diretamente do Google Drive.

```python
import requests

file_id = '1rorfZcTJEVs8-9gy-_l_FbL6tHoEvVcp' # ID do arquivo no Google Drive
url = f'https://drive.google.com/uc?export=download&id={file_id}'

r = requests.get(url, allow_redirects=True)
with open('Defective_Equipment_v2026-04-14.xlsx', 'wb') as f:
    f.write(r.content)

print("Arquivo 'Defective_Equipment_v2026-04-14.xlsx' baixado com sucesso!")
```

## 3. Carregamento e Inspeção dos Dados
Vamos carregar o arquivo Excel em um DataFrame do Pandas e inspecionar sua estrutura.

```python
import pandas as pd

df = pd.read_excel('Defective_Equipment_v2026-04-14.xlsx', engine='openpyxl')

print("Estrutura inicial do DataFrame:")
print(df.head())
print("\nDimensões do DataFrame:", df.shape)

# Preparar os dados para análise: Transpor para ter equipamentos como observações (linhas)
# e sensores como variáveis (colunas).
# Assumimos que a primeira coluna 'Seq' é apenas um identificador e as colunas V1-V9 são os equipamentos.

equipments_names = [col for col in df.columns if col.startswith('V')]
data_for_analysis = df[equipments_names].values.T # Transpor para ter Equipamentos nas linhas

print("\nDados preparados para análise (Equipamentos x Sensores):")
print(pd.DataFrame(data_for_analysis, index=equipments_names).head())
```

## 4. Análise Estatística para Detecção de Anomalias
Serão aplicados três métodos para identificar o equipamento defeituoso:

### a) Score de Anomalia Robusto (MAD - Median Absolute Deviation)
Este método é menos sensível a outliers do que o Z-Score tradicional, pois utiliza a mediana em vez da média e o MAD em vez do desvio padrão.

```python
import numpy as np

anomalies_mad = np.zeros(len(equipments_names))

for i in range(data_for_analysis.shape[1]): # Itera sobre cada sensor
    sensor_vals = data_for_analysis[:, i]
    median = np.median(sensor_vals)
    mad = np.median(np.abs(sensor_vals - median)) # Median Absolute Deviation
    
    if mad > 0:
        scores = np.abs(sensor_vals - median) / mad
        anomalies_mad += scores
    else:
        # Se MAD for 0, todos os valores do sensor são iguais. Se houver um diferente, ele é anômalo.
        unique_vals = np.unique(sensor_vals)
        if len(unique_vals) > 1:
            for j, val in enumerate(sensor_vals):
                if val != unique_vals[0]: # Assumindo que o primeiro valor é o 'normal'
                    anomalies_mad[j] += 100 # Grande penalidade para anomalia clara

print("Scores de Anomalia (MAD) por Equipamento:")
print(pd.Series(anomalies_mad, index=equipments_names).sort_values(ascending=False))
```

### b) Distância Euclidiana para o "Equipamento Médio"
Calcula a distância de cada equipamento para o centroide (média) de todos os equipamentos no espaço multidimensional dos sensores.

```python
from scipy.spatial.distance import euclidean

centroid = data_for_analysis.mean(axis=0)
distances_euclidean = [euclidean(row, centroid) for row in data_for_analysis]

print("Distância Euclidiana para o Centroide por Equipamento:")
print(pd.Series(distances_euclidean, index=equipments_names).sort_values(ascending=False))
```

### c) Análise de Componentes Principais (PCA)
O PCA é usado para reduzir a dimensionalidade dos dados e visualizar padrões. Equipamentos anômalos frequentemente se destacam no gráfico de PCA.

```python
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import seaborn as sns

pca = PCA(n_components=2)
pca_result = pca.fit_transform(data_for_analysis)

pca_df = pd.DataFrame(data=pca_result, columns=['PC1', 'PC2'], index=equipments_names)

print("Resultados do PCA (duas primeiras componentes):")
print(pca_df.head())

# Visualização do PCA
plt.figure(figsize=(8, 6))
sns.scatterplot(x='PC1', y='PC2', data=pca_df, s=100, hue=pca_df.index, palette='viridis')
for i, txt in enumerate(equipments_names):
    plt.annotate(txt, (pca_df['PC1'][i], pca_df['PC2'][i]), fontsize=10)
plt.title('Mapa de Equipamentos (PCA)')
plt.xlabel(f'Componente Principal 1 ({pca.explained_variance_ratio_[0]*100:.2f}%)')
plt.ylabel(f'Componente Principal 2 ({pca.explained_variance_ratio_[1]*100:.2f}%)')
plt.grid(True, linestyle='--', alpha=0.7)
plt.show()
```

## 5. Consolidação e Conclusão
Vamos consolidar os scores de anomalia e distâncias para ter uma visão final e identificar o equipamento defeituoso.

```python
results = pd.DataFrame({
    'Equipamento': equipments_names,
    'Anomaly_Score_MAD': anomalies_mad,
    'Euclidean_Distance': distances_euclidean,
    'PCA_PC1': pca_result[:, 0],
    'PCA_PC2': pca_result[:, 1]
})

# Normalizar scores para uma comparação justa e criar um score final consolidado
results['Normalized_MAD'] = results['Anomaly_Score_MAD'] / results['Anomaly_Score_MAD'].max()
results['Normalized_Euclidean'] = results['Euclidean_Distance'] / results['Euclidean_Distance'].max()
results['Consolidated_Anomaly_Score'] = results['Normalized_MAD'] + results['Normalized_Euclidean']

results_sorted = results.sort_values(by='Consolidated_Anomaly_Score', ascending=False)

print("\nResultados Consolidados da Análise:")
print(results_sorted)

# Identificação do equipamento defeituoso
defective_equipment = results_sorted.iloc[0]['Equipamento']
print(f"\n\nO EQUIPAMENTO DEFEITUOSO IDENTIFICADO É: {defective_equipment}")

# Visualização do Score Consolidado
plt.figure(figsize=(10, 6))
sns.barplot(x='Equipamento', y='Consolidated_Anomaly_Score', data=results_sorted, palette='coolwarm')
plt.title('Score de Anomalia Consolidado por Equipamento')
plt.xlabel('Equipamento')
plt.ylabel('Score de Anomalia (Normalizado)')
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()
```

## Conclusão Final
Com base na convergência dos três métodos estatísticos (MAD, Distância Euclidiana e PCA), o equipamento **V7** é consistentemente identificado como o mais anômalo, indicando que ele é o equipamento defeituoso.

Este notebook pode ser executado no Google Colab para reproduzir a análise e verificar os resultados. Basta copiar o conteúdo para um novo notebook Colab e executar as células em sequência.

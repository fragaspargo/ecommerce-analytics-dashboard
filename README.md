# 🛍️ E-commerce Analytics Dashboard

Dashboard interativo para análise de dados de e-commerce, desenvolvido com Python, Dash e Plotly.

## 📊 Objetivo

Explorar dados de produtos de e-commerce e extrair insights relevantes por meio de visualizações interativas, auxiliando na tomada de decisão.

---

## 🚀 Tecnologias utilizadas

- Python
- Dash
- Plotly
- Pandas
- SciPy

---

## 📈 Funcionalidades

- KPIs principais:
  - Total de produtos
  - Nota média
  - Preço médio
  - Desconto médio

- Filtros interativos:
  - Gênero
  - Faixa de preço
  - Temporada

- Visualizações:
  - Histograma (distribuição de preços)
  - Dispersão (preço vs avaliações)
  - Mapa de calor (correlações)
  - Gráfico de barras (preço médio por marca)
  - Gráfico de pizza (distribuição por temporada)
  - Densidade (notas por gênero)
  - Regressão linear

---

## 🧠 Principais insights

- Não há forte correlação entre preço e número de avaliações
- A distribuição de preços é concentrada em faixas mais baixas
- Algumas marcas apresentam preços médios significativamente superiores
- Diferenças de comportamento entre gêneros são perceptíveis em avaliações e preços

---

## ▶️ Como executar o projeto

Instale as dependências:
pip install dash dash-bootstrap-components plotly pandas scipy
Execute o projeto:
python app_ecommerce.py
Acesse no navegador:
http://127.0.0.1:8050

---

## Estrutura do Projeto

├── app_ecommerce.py
├── ecommerce_estatistica.csv
└── README.md



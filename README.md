# viagens_portal — Explorador Interativo de Viagens a Serviço do Governo

Aplicação web interativa desenvolvida com **Bokeh Server** e **Pandas** para a disciplina de **LawTechs** no **PPGIHD / UFRRJ** (2019), voltada à exploração e visualização de dados públicos sobre passagens e viagens a serviço do Governo Federal (Portal da Transparência).

## Funcionalidades (`viagens/`)

- **Filtros interativos:** Órgão Superior, Órgão Solicitante (atualizado dinamicamente conforme o Órgão Superior), Companhia Aérea, intervalo de datas de embarque, *No-Show*, viagem remarcada e situação do bilhete.
- **Gráfico de dispersão configurável:** escolha livre das variáveis nos eixos X e Y entre órgão superior, órgão solicitante, valor de tarifa comercial, companhia aérea, classe tarifária, *no-show*, remarcação, valor de reembolso e situação do bilhete.
- **Tooltips informativos:** inspeção detalhada dos atributos de cada viagem diretamente sobre os pontos do gráfico.

## Estrutura do repositório

| Caminho | Descrição |
|---|---|
| `viagens/main.py` | Aplicação principal em Bokeh Server para exploração dos dados de viagens |
| `viagens/description.html` | Cabeçalho descritivo exibido no topo do painel |
| `viagens/Teste.ipynb` | Notebook exploratório de apoio |
| `viagens/*.txt` | Listas de valores únicos utilizadas para popular os menus de filtro |
| `requirements.txt` | Dependências Python do projeto |

## Requisitos e execução

```bash
pip install -r requirements.txt
bokeh serve --show viagens
```

### Dados de entrada

O arquivo CSV bruto (`data/dadosbrutos3.csv`, separado por `;`, obtido no Portal da Transparência — Viagens a Serviço) não está versionado no repositório devido ao tamanho.

Para executar localmente:
1. Coloque o CSV em `data/dadosbrutos3.csv` (ou defina a variável de ambiente `VIAGENS_CSV_PATH` apontando para o arquivo).
2. Inicie o servidor com `bokeh serve --show viagens`.

> **Nota de compatibilidade:** Desenvolvido originalmente com **Bokeh 1.x / 2.x** (`plot_height`/`plot_width` foram renomeados para `height`/`width` no Bokeh >= 3.0).
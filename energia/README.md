# Projeto Energia: Mapeamento de Distribuidora para Estado

## Objetivo

Este trabalho foi feito para resolver um problema da base [energia.xlsx](./energia.xlsx): a planilha original possui a coluna `Sigla`, que identifica a distribuidora de energia, mas nao possui uma coluna `ESTADO`.

O objetivo foi:

1. Extrair todas as distribuidoras existentes em `energia.xlsx`.
2. Pesquisar, preferencialmente em fontes oficiais, a quais estados cada distribuidora pertence ou atende.
3. Criar uma tabela auxiliar para mapear `Sigla -> Estado(s)`.
4. Atualizar o script [energia.py](./energia.py) para incorporar esse mapeamento ao `DataFrame`.
5. Tratar tambem os casos em que uma distribuidora atende mais de um estado.

## Arquivos Gerados e Utilizados

### Arquivos principais

- [energia.xlsx](./energia.xlsx)
  Base original analisada.

- [energia.py](./energia.py)
  Script principal para leitura da planilha e incorporacao da coluna `ESTADO`.

- [mapa_distribuidora_estado.csv](./mapa_distribuidora_estado.csv)
  Tabela auxiliar final contendo o mapeamento das distribuidoras para estado(s).

### Arquivos auxiliares de pesquisa

- [distribuidoras_energia.txt](./distribuidoras_energia.txt)
  Lista de distribuidores unicos extraidos da coluna `Sigla` da planilha.

- [aneel_indger_sigagentes.txt](./aneel_indger_sigagentes.txt)
  Lista de siglas oficiais de agentes encontrada em base aberta da ANEEL para comparacao.

- [aneel_ouvidoria_sigagente_uf_counts.csv](./aneel_ouvidoria_sigagente_uf_counts.csv)
  Consolidacao auxiliar usada para validar relacao entre agente e UF com base em dados da ANEEL.

## O que foi encontrado na planilha original

A planilha `energia.xlsx` possui:

- 1 aba: `Export`
- 150.001 linhas no intervalo `A1:N150001`
- cabecalho na primeira linha

As colunas identificadas foram:

- `Sigla`
- `Início Vigência`
- `Fim Vigência`
- `Base Tarifária`
- `Subgrupo`
- `Modalidade`
- `Classe`
- `Subclasse`
- `Detalhe`
- `Acessante`
- `Posto`
- `Unidade`
- `TUSD`
- `TE`

Ponto central do desafio:

- a coluna `Sigla` existe
- a coluna `ESTADO` nao existe
- logo, o estado precisou ser inferido por mapeamento externo

## Metodologia Utilizada

### 1. Extracao das distribuidoras unicas

Primeiro foi extraida a lista unica de distribuidores presentes em `energia.xlsx`. O total encontrado foi:

- 75 distribuidoras unicas

Essa lista foi salva em [distribuidoras_energia.txt](./distribuidoras_energia.txt).

### 2. Uso de fonte oficial primaria da ANEEL

A principal fonte utilizada foi a base aberta da ANEEL conhecida como `INDGER`, porque ela traz:

- `SigAgente`
- `NomAgente`
- `CodMunicipioIBGE`

Com `CodMunicipioIBGE`, foi possivel derivar o estado do municipio e, portanto, obter uma evidencia forte do estado de atuacao do agente.

Essa foi a melhor fonte para:

- distribuidoras com nome atual padronizado
- cooperativas e permissionarias menores
- agentes em que a sigla da planilha batia com o nome oficial da ANEEL

### 3. Uso de fonte oficial secundaria da ANEEL

Tambem foi utilizada a base `ouvidoria-setorial-aneel`, que possui:

- `SigAgente`
- `SigUF`

Essa base foi usada como apoio, especialmente para:

- validacao historica
- comparacao entre agente e UF dominante
- checagem de casos em que havia ruidos ou multiplos estados

Ela nao foi usada sozinha como fonte final para todos os casos, porque pode haver ruido de UF em registros historicos ou atipicos.

### 4. Pesquisa complementar em documentos oficiais

Para os casos que nao batiam diretamente no `INDGER`, foram consultados documentos oficiais da ANEEL e, em alguns casos, documentos oficiais da CPFL. Isso foi necessario principalmente para:

- aliases historicos
- nomes antigos
- siglas com codificacao quebrada
- distribuidoras incorporadas ou unificadas
- casos multiestado

### 5. Tratamento de codificacao

Alguns nomes na planilha aparecem com problema de acentuacao, por exemplo:

- `CeraÃ§a`
- `Ceral AnitÃ¡polis`
- `CermissÃµes`
- `CooperalianÃ§a`

Por isso, o script foi ajustado para:

- reparar mojibake quando possivel
- remover acentos
- normalizar para caixa alta
- comparar por uma chave normalizada em vez do texto bruto

## Criterio de Confianca

Foi adotado o seguinte criterio:

- `ALTA`: quando houve base oficial direta da ANEEL ou documento oficial suficiente para determinar o estado com seguranca.

No arquivo final [mapa_distribuidora_estado.csv](./mapa_distribuidora_estado.csv), todas as 75 entradas ficaram com confianca `ALTA`.

## Como o mapeamento foi construido

O arquivo final [mapa_distribuidora_estado.csv](./mapa_distribuidora_estado.csv) possui as colunas:

- `SIGLA_PLANILHA`
  Nome exatamente como aparece na base ou equivalente historico tratado.

- `SIGLA_OFICIAL`
  Nome oficial ou forma consolidada usada como referencia.

- `ESTADOS`
  Estado unico ou multiplos estados separados por `|`.

- `FONTE`
  Tipo de fonte usada para fundamentar o mapeamento.

- `CONFIANCA`
  Grau de confianca atribuido.

- `OBSERVACAO`
  Observacoes relevantes sobre alias, historico ou multiestado.

## Casos multiestado

Foi pedido explicitamente que o trabalho tratasse estados com mais de uma distribuidora e tambem distribuidoras que atendem mais de um estado.

Os casos multiestado identificados no mapa final foram:

- `Ceres` -> `MG|RJ`
- `CPFL Mococa` -> `MG|SP`
- `CPFL Santa Cruz` -> `MG|PR|SP`
- `CPFL Santa Cruz (anterior)` -> `PR|SP`

### Observacao importante

Uma mesma UF pode aparecer associada a varias distribuidoras diferentes. Isso e esperado e nao representa erro.

Exemplo:

- `SP` aparece em varias distribuidoras
- `SC` aparece em varias distribuidoras
- `RS` aparece em varias distribuidoras

Ou seja:

- o mapeamento nao e `estado -> distribuidora unica`
- o mapeamento e `distribuidora -> estado(s)`

## Validacoes realizadas

As seguintes validacoes foram feitas:

### 1. Cobertura total da base

Foi comparada a lista de 75 siglas extraidas de `energia.xlsx` com as 75 siglas cadastradas em `mapa_distribuidora_estado.csv`.

Resultado:

- 75 siglas na origem
- 75 siglas no mapa
- 0 diferencas na comparacao normalizada

### 2. Controle de duplicidade no mapa

O script [energia.py](./energia.py) verifica se existe duplicidade da chave normalizada da distribuidora no mapa auxiliar.

Se houver duplicidade, ele levanta erro.

### 3. Controle de falhas de merge

O script [energia.py](./energia.py) tambem verifica se restou alguma distribuidora sem estado mapeado.

Se isso acontecer, ele levanta erro com a lista de siglas faltantes.

### 4. Explosao de multiestado

Quando `ESTADOS` contem mais de um UF separado por `|`, o script cria uma lista e usa `explode`, gerando uma linha por estado.

Isso garante que a coluna final `ESTADO` fique em formato adequado para analise.

## O que foi alterado em `energia.py`

O arquivo [energia.py](./energia.py) foi atualizado para:

1. Ler `energia.xlsx`.
2. Ler `mapa_distribuidora_estado.csv`.
3. Reparar nomes com codificacao quebrada.
4. Normalizar texto para criar chave de comparacao.
5. Fazer `merge` com o mapa auxiliar.
6. Criar a coluna `ESTADO`.
7. Explodir automaticamente os casos multiestado.
8. Validar faltantes e duplicidades.

### Funcoes adicionadas ou ajustadas

- `reparar_mojibake`
  Tenta corrigir nomes com acentuacao quebrada.

- `normalizar_texto`
  Remove acentos, normaliza espacos e converte para caixa alta.

- `carregar_mapa_distribuidora_estado`
  Carrega o CSV auxiliar e valida duplicidades de chave.

- `adicionar_estado_por_distribuidora`
  Faz o `merge` do `DataFrame` principal com a tabela auxiliar e cria `ESTADO`.

## Exemplo de uso

```python
from energia import carregar_excel_em_dataframe, adicionar_estado_por_distribuidora

df = carregar_excel_em_dataframe()
df_com_estado = adicionar_estado_por_distribuidora(df)

print(df_com_estado.head())
```

## Estrategia adotada para casos ambiguos

Alguns nomes precisaram de interpretacao cuidadosa:

- nomes historicos
- alias
- distribuidores incorporados
- nomes com acentos quebrados

Nesses casos, a regra foi:

1. preferir correspondencia oficial exata da ANEEL
2. quando nao havia correspondencia exata, usar documento oficial da ANEEL
3. quando o caso envolvia unificacao CPFL, usar documentacao oficial da CPFL e cruzar com evidencias da ANEEL
4. registrar observacao no CSV final

## Principais Casos Especiais Documentados

### `Castro - DIS`

Mapeado para:

- `PR`

Justificativa:

- corresponde a `Castro-DIS`
- a documentacao oficial da ANEEL situa a distribuidora no municipio de Castro, estado do Parana

### `CeraÃ§a`

Mapeado para:

- `SC`

Justificativa:

- trata-se de `Ceraça`
- validado por base oficial da ANEEL

### `Ceral AnitÃ¡polis`

Mapeado para:

- `SC`

Justificativa:

- trata-se de `Ceral Anitápolis`
- validado por base oficial da ANEEL

### `CermissÃµes`

Mapeado para:

- `RS`

Justificativa:

- trata-se de `Cermissões`
- validado por base oficial da ANEEL

### `CooperalianÃ§a`

Mapeado para:

- `SC`

Justificativa:

- trata-se de `Cooperaliança`
- validado por base oficial da ANEEL

### `CERR`

Mapeado para:

- `RR`

Justificativa:

- corresponde a Companhia Energetica de Roraima
- documentacao oficial da ANEEL indica a area anteriormente atendida pela CERR em Roraima

### `CFLO`

Mapeado para:

- `PR`

Justificativa:

- corresponde a Companhia Forca e Luz do Oeste
- documentacao oficial da ANEEL vincula a concessao ao Parana

### `CNEE`

Mapeado para:

- `SP`

Justificativa:

- corresponde a Companhia Nacional de Energia Eletrica
- a documentacao consultada situa a companhia em municipios do interior de Sao Paulo

### `EDEVP`

Mapeado para:

- `SP`

Justificativa:

- corresponde a Empresa de Distribuicao de Energia Vale Paranapanema
- documentacao oficial da ANEEL cita municipios do estado de Sao Paulo

### `CPFL Leste Paulista`

Mapeado para:

- `SP`

Justificativa:

- documentacao oficial e referencias regulatórias da ANEEL apontam concessao em Sao Paulo

### `CPFL Sul Paulista`

Mapeado para:

- `SP`

Justificativa:

- documentacao oficial e referencias regulatorias da ANEEL apontam concessao em Sao Paulo

### `CPFL Mococa`

Mapeado para:

- `MG|SP`

Justificativa:

- ha evidencia oficial de atuacao em Mococa, em Sao Paulo, e em municipios mineiros como Arceburgo, Itamogi e Monte Santo de Minas

### `CPFL Santa Cruz`

Mapeado para:

- `MG|PR|SP`

Justificativa:

- documentacao oficial da CPFL informa a area atual da concessao distribuida por Sao Paulo, Parana e Minas Gerais

### `CPFL Santa Cruz (anterior)`

Mapeado para:

- `PR|SP`

Justificativa:

- mantido como caso historico anterior a unificacao mais ampla da concessao

### `Celesc-DIS`

Mapeado para:

- `SC`

Justificativa:

- apesar de bases auxiliares historicas poderem mostrar ocorrencias residuais em outros UFs, a documentacao oficial da ANEEL descreve a area de concessao como concentrada em Santa Catarina

### `Copel-DIS`

Mapeado para:

- `PR`

Justificativa:

- pelos mesmos motivos metodologicos, foi adotado o estado principal e oficial da concessao

### `Ceres`

Mapeado para:

- `MG|RJ`

Justificativa:

- a cooperativa possui relacao com Resende e Itatiaia no Rio de Janeiro e tambem Bocaina de Minas em Minas Gerais

## Limitacoes

1. O mapeamento foi feito por distribuidora, nao por municipio.
2. Em casos historicos, a area de concessao pode ter mudado ao longo do tempo.
3. O arquivo `energia.xlsx` nao traz municipio, apenas a distribuidora.
4. Portanto, quando uma distribuidora atende mais de um estado, a unica forma segura sem geografia mais detalhada e registrar todos os estados identificados.

## Resultado Final

O resultado do trabalho foi:

- criacao do arquivo [mapa_distribuidora_estado.csv](./mapa_distribuidora_estado.csv)
- atualizacao do arquivo [energia.py](./energia.py)
- cobertura integral das 75 distribuidoras identificadas na base
- tratamento de aliases, nomes historicos, codificacao quebrada e casos multiestado

## Fontes Oficiais Consultadas

### Dados abertos da ANEEL

- Ouvidoria Setorial ANEEL:
  https://dadosabertos.aneel.gov.br/api/3/action/package_show?id=ouvidoria-setorial-aneel

- Pesquisa de pacote `INDGER`:
  https://dadosabertos.aneel.gov.br/api/3/action/package_search?q=INDGER

### Documentos e paginas oficiais da ANEEL

- CELESC-DIS em Santa Catarina:
  https://www2.aneel.gov.br/cedoc/nreh2009856.pdf

- Castro-DIS no Parana:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=414&idNoticia=14425

- CERAL DIS no Parana:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=1&idNoticia=6665

- EDEVP em Sao Paulo:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=425&idNoticia=2810

- CNEE em Sao Paulo:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=425&idNoticia=8676

- CERR em Roraima:
  https://www2.aneel.gov.br/cedoc/ren2016748.html

- Ceraça:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=425&idNoticia=8836

- Certaja Energia no Rio Grande do Sul:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=1&idNoticia=3998

- Ceres:
  https://biblioteca.aneel.gov.br/acervo/detalhe/248840

- CFLO e outras concessoes historicas:
  https://www2.aneel.gov.br/aplicacoes_liferay/noticias_area/dsp_detalheNoticia.cfm?idAreaNoticia=1&idNoticia=8876

### Documentos oficiais da CPFL

- Documento institucional com informacao da area atual da CPFL Santa Cruz:
  https://ri.cpfl.com.br/Download.aspx?Arquivo=ppJOuVjC1xAIdBWbJYeeZA%3D%3D

- Documento regulatorio com referencias a CPFL Mococa e processo de unificacao:
  https://antigo.aneel.gov.br/web/guest/audiencias-publicas-antigas?_participacaopublica_WAR_participacaopublicaportlet_ideDocumento=17925&_participacaopublica_WAR_participacaopublicaportlet_jspPage=%2Fhtml%2Fpp%2Fvisualizar.jsp&_participacaopublica_WAR_participacaopublicaportlet_tipoFaseReuniao=fase&p_p_cacheability=cacheLevelPage&p_p_col_count=2&p_p_col_id=column-2&p_p_col_pos=2&p_p_id=participacaopublica_WAR_participacaopublicaportlet&p_p_lifecycle=2&p_p_mode=view&p_p_state=normal

## Observacao Final

O script foi preparado para uso local, mas a execucao completa com `python energia.py` nao pode ser validada neste ambiente porque o executavel `python.exe` estava bloqueado pelo sistema no momento da verificacao.

Mesmo assim, a cobertura do mapa foi validada por comparacao entre:

- lista de distribuidoras extraidas da planilha
- lista de distribuidoras presentes no mapa auxiliar

Resultado final da validacao estrutural:

- 75 distribuidoras na origem
- 75 distribuidoras no mapa
- 0 divergencias apos normalizacao

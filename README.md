# 🐋 Pipeline de Dados com Arquitetura Medalhão e Containers

### 🎯 Contexto do projeto

O projeto proposto durante a disciplina de Fundamentos da Engenharia de Dados tem por objetivo: ingerir os dados via requests e criar a camada SOR; realizar o processo de data quality dos dados ingeridos; harmonizar os dados da camada SOR para a camada SOT; modelar as tabelas da camada SOT e gravá-las na camada SPEC em um banco de dados; e, por fim, consumir as informações da camada SPEC através de uma ferramenta de visualização de dados. Para garantir a reprodutibilidade e compatibilidade, toda a infraestrutura deverá obrigatóriamente ser desenvolvida utilizando containers.

### 🔍 Diagrama de alto nível do projeto

<div style="text-align:center">
    <img src="docs/0-architecture.svg" style="width:1920px; heigth:1080px"/>
</div>

### ✅ Requisitos para reprodução do projeto

1. <a href="https://zorin.com/os/">Zorin OS</a>: 18.0.0;

2. <a href="https://www.docker.com/">Docker</a>: 29.3.1;

3. <a href="https://git-scm.com/">Git</a>: 2.43.0.

### 🤝🏻 Passo a passo detalhado para reprodução do projeto

1. Clone o repositório do projeto:

```bash
git clone https://github.com/leonardosantosrocha/usp-fed-medallion-architecture-using-containers.git
```

2. Entre no diretório do repositório clonado:

```bash
cd caminho/para/raiz/repositorio/clonado/etapa/anterior
```

3. Na raiz do repositório, crie o arquivo '.env' para armazenar as credenciais com segurança:

```bash
cat <<EOF > .env
POSTGRES_HOST=postgres
POSTGRES_DB=my_database
POSTGRES_USER=my_admin
POSTGRES_PASSWORD=my_password
POSTGRES_PORTS="5433:5432"
POSTGRES_PORT=5432
GRAFANA_PORTS="3000:3000"
GRAFANA_ADMIN_USER=my_admin
GRAFANA_ADMIN_PASSWORD=my_password
EOF
```

4. Na raiz do repositório, crie as imagens do arquivo 'docker-compose.yml':

```bash
docker compose build --no-cache
```

5. Na raiz do repositório, suba as imagens dos containers 'postgres-app', 'etl-app' e 'grafana-app':

```bash
docker compose up -d
```

6. Na raiz do repositório, verifique se todos os containers subiram corretamente:

```bash
docker ps -a
```

7. Abra o navegador, digite 'http://localhost:3000' e faça login com as credenciais do arquivo '.env':

<img src="docs/0-grafana.png" style="width:1920px; heigth:1080px"/>

8. Clique no menu 'Connections' e siga para 'Data sources':

<img src="docs/1-grafana.png" style="width:1920px; heigth:1080px"/>

9. Digite 'postgresql' na barra de pesquisa e selecione:

<img src="docs/2-grafana.png" style="width:1920px; heigth:1080px"/>

10. Preencha as informações da página 'Connections' de acordo com os valores definidos para as variáveis do arquivo '.env'.

<img src="docs/3-grafana.png" style="width:1920px; heigth:1080px"/>

11. Após preencher, clique em 'Save & test' e, em seguida, em 'building dashboard':

<img src="docs/4-grafana.png" style="width:1920px; heigth:1080px"/>

12. Agora o projeto já está apto para construção de dashboards:

<img src="docs/5-grafana.png" style="width:1920px; heigth:1080px"/>

13. Resultado final do dashboard construído (disponível para reprodução no diretório './etc/grafana-dashboard.json'):

<img src="docs/6-grafana.png" style="width:1920px; heigth:1080px"/>


### ⚙️ Detalhes sobre a execução dos containers do projeto

1. Os containers foram orquestrados para executarem na seguinte ordem: 'postgres-app', 'etl-app' e 'grafana-app':

<div style="text-align:center">
    <img src="docs/1-architecture.svg" style="width:1920px; heigth:1080px"/>
</div>

2. No 'postgres-app', como vemos no arquivo 'docker-compose.yml' disponível na raiz do projeto, a imagem oficial do <a href="https://www.postgresql.org/">PostgreSQL 18</a> é utilizada como base para construção do container. Nessa mesma etapa, definimos variáveis como: container-name (para identificação o container); environment (banco de dados, usuário e senha); ports (portas internas e externas); volumes (para armazenamento); networks (para comunicação com outros containers); healthcheck (para sinalizar o status do container).

```yml
  postgres:
    image: postgres:18
    container_name: postgres-app
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "${POSTGRES_PORTS}"
    volumes:
      - postgres_data:/var/lib/postgresql
    networks:
      - data-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 10
```

3. Como vemos a seguir, podemos utilizar o comando 'docker ps -a' para listar todos os containers e, em seguida, o comando 'docker exec -it CONTAINER_ID my_admin -d my_database' para acessar o <a href="https://www.postgresql.org/">PostgreSQL</a> através do container 'postgres-app'. Com isso, podemos executar consultas SQL para validar se os dados foram processados pelo container 'etl-app'.

<div style="text-align:center">
    <img src="docs/0-container.png" style="width:1920px; heigth:1080px"/>
</div>

4. No 'etl-app', como vemos no arquivo 'Dockerfile' disponível no diretório 'app', construímos uma imagem personalizada para orquestrar o nosso pipeline de dados. Dessa forma, distribuímos as tarefas para cada um dos arquivos Python disponíveis em 'app/src' e em seus sub-diretórios, o que facilita o processo de manutenção e evolução do pipeline: 

- 'app/src/script.py', responsável por realizar a orquestração dos scripts; 
- 'app/src/quality.py', responsável por realizar o processo de qualidade de dados da camada SOR;
- 'app/src/{0-sor;1-sot;2-spec}', responsável por realizar o processo de ETL da sua respectiva camada.

```
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

COPY data/ ./data/

ENV PYTHONUNBUFFERED=1

CMD ["python", "src/script.py"]
```

5. Como visto anteriormente, podemos utilizar o comando 'docker ps -a' para listar todos os containers e, em seguida, o comando 'docker logs CONTAINER_ID' para acessar o log de execução do container 'etl-app'. Com isso, podemos visualizar todas as etapas do pipeline de dados.

6. Na primeira etapa, removemos o diretório 'app/data', com isso garantimos que caso o processo seja executado 2 ou mais vezes, o mesmo não quebrará ou manterá arquivos indesejados.

7. Na segunda etapa, realizamos a captura dos conjuntos de dados <a href="https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page">High Volume FHV Trips Data</a> e <a href="https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page">Taxi Zone Lookup Table</a>: o primeiro, possui milhões de registros de solicitações de viagens de transporte privado (ex.: Uber e Lyft); e, o segundo, uma tabela de domínio, onde encontramos o ID das localizações e as suas respectivas descrições. Para isso, implementei duas funções 'years_and_months_between_two_dates' e 'extract_data_from_data_source': a primeira, responsável por gerar uma lista com todos os meses entre duas datas; e, a segunda, responsável por extrair os arquivos de uma lista de períodos. Com isso, utilizamos a função 'main' do arquivo 'app/src/0-sor/script.py' para executar as funções e construir a camada SOR.

<div style="text-align:center">
    <img src="docs/1-container.png" style="width:1920px; heigth:1080px"/>
</div>

8. Na terceira etapa, realizamos o processo de qualidade da camada SOR. Para isso, poderíamos utilizar ferramentas como o <a href="https://greatexpectations.io/">great expectations</a>, entretanto, optei por criar todo o processo de data quality manualmente, ou seja, desenvolvi o arquivo 'app/src/quality.py' com 10 validações do ponto de vista de Engenharia de Dados (ex.: volume de registros, colunas da tabela, tipos de dados e etc) e de Produtos/Negócios (ex.: embarque antes da solicitação, desembarque antes do embarque, pagamentos negativos e etc):

- check_number_of_rows_over_a_million
- check_expected_schema
- check_expected_dtypes
- check_percent_of_nulls
- check_pickup_before_request
- check_dropoff_before_pickup
- check_travel_time_less_than_zero
- check_numerical_columns_consistency
- check_outliers_in_numerical_columns
- check_tips_without_fare

<div style="text-align:center">
    <img src="docs/2-container.png" style="width:1920px; heigth:1080px"/>
</div>

9. Na quarta etapa, extraímos uma amostra de 5% de dados de cada um dos arquivos da camada SOR (por padrão, 12 arquivos, onde cada representa 1 mês de 2025), removemos todos os casos de atenção apontados durante o processo de data quality e, por fim, realizamos a união de todas as amostras. Para isso, implementei duas funções 'extract_data_from_sor' e 'transform_and_load_data_to_sot' que são chamadas na função 'main' do arquivo 'app/src/1-sot/script.py' para executar as funções e construir a camada SOT considerando todo o processo de qualidade.

10. Na quinta e última etapa, aplicamos a modelagem fato/dimensão para definir quais serão as tabelas criadas (trechos de 'create table') e as cargas a serem realizadas (trechos de 'insert into') utilizando a conexão do <a href="https://duckdb.org/">DuckDB</a> (do container 'etl-app') com o <a href="https://www.postgresql.org/">PostgreSQL</a> (do container 'postgres-app'). Para isso, utilizei a função 'main' do arquivo 'app/src/2-spec/script.py' para realizar a conexão com o banco de dados e, por fim, executar todos os scripts do tipo 'create table' e 'insert into'.

<div style="text-align:center">
    <img src="docs/3-container.png" style="width:1920px; heigth:1080px"/>
</div>

### 🎲 Modelagem e metadados das tabelas utilizadas para desenvolver o projeto

<div style="text-align:center">
    <img src="docs/0-modeling.svg" style="width:1920px; heigth:1080px"/>
</div>

1. tb_dim_datetime

| Nome do campo | Datatype  | Descrição                                                                                               |
| ------------- | --------- | ------------------------------------------------------------------------------------------------------- |
| datetime_id   | TIMESTAMP | Identificador temporal associado ao evento da viagem (derivado de request, pickup ou dropoff datetime). |
| year          | INT       | Ano da data/hora da viagem.                                                                             |
| month         | INT       | Mês da data/hora da viagem (1–12).                                                                      |
| day           | INT       | Dia do mês da data/hora da viagem.                                                                      |
| hour          | INT       | Hora do dia da viagem (0–23).                                                                           |
| weekday       | INT       | Dia da semana da viagem (0–6 ou 1–7, dependendo da convenção adotada).                                  |

2. tb_dim_location

| Nome do campo | Datatype | Descrição                                                              |
| ------------- | -------- | ---------------------------------------------------------------------- |
| location_id   | INT      | Identificador único da localização (corresponde ao LocationID do TLC). |
| zone          | VARCHAR  | Nome da zona geográfica associada ao LocationID.                       |
| borough       | VARCHAR  | Borough (distrito) de NYC onde a zona está localizada.                 |
| service_zone  | VARCHAR  | Tipo de zona de serviço (ex: Boro Zone, Yellow Zone, etc.).            |

3. tb_dim_hvfhs_license

| Nome do campo     | Datatype | Descrição                                                                          |
| ----------------- | -------- | ---------------------------------------------------------------------------------- |
| hvfhs_license_num | VARCHAR  | Código da licença da empresa HVFHS (High Volume For-Hire Service), ex: Uber, Lyft. |
| company_name      | VARCHAR  | Nome da empresa associada à licença HVFHS.                                         |

4. tb_dim_base

| Nome do campo | Datatype | Descrição                                                                          |
| ------------- | -------- | ---------------------------------------------------------------------------------- |
| base_num      | VARCHAR  | Identificador da base operacional (base de despacho ou origem) associada à viagem. |

5. tb_fact_trip

| Nome do campo        | Datatype         | Descrição                                                                       |
| -------------------- | ---------------- | ------------------------------------------------------------------------------- |
| hvfhs_license_num    | VARCHAR          | Chave estrangeira para a dimensão de licença (empresa prestadora do serviço).   |
| dispatching_base_num | VARCHAR          | Identificador da base responsável pelo despacho da viagem.                      |
| originating_base_num | VARCHAR          | Identificador da base de origem da viagem.                                      |
| request_datetime     | TIMESTAMP        | Data/hora em que a corrida foi solicitada pelo passageiro.                      |
| pickup_datetime      | TIMESTAMP        | Data/hora em que o passageiro foi embarcado.                                    |
| dropoff_datetime     | TIMESTAMP        | Data/hora em que a viagem foi finalizada.                                       |
| pulocationid         | INT              | Identificador da localização de embarque (pickup), chave para dim_location.     |
| dolocationid         | INT              | Identificador da localização de desembarque (dropoff), chave para dim_location. |
| trip_miles           | DOUBLE PRECISION | Distância total da viagem em milhas.                                            |
| trip_time            | BIGINT           | Duração total da viagem em segundos.                                            |
| base_passenger_fare  | DOUBLE PRECISION | Tarifa base cobrada do passageiro.                                              |
| tolls                | DOUBLE PRECISION | Valor de pedágios cobrados durante a viagem.                                    |
| bcf                  | DOUBLE PRECISION | Black Car Fund (taxa obrigatória aplicada às corridas HVFHS).                   |
| sales_tax            | DOUBLE PRECISION | Imposto sobre vendas aplicado à corrida.                                        |
| congestion_surcharge | DOUBLE PRECISION | Taxa de congestionamento (aplicada em áreas específicas de NYC).                |
| airport_fee          | DOUBLE PRECISION | Taxa adicional para viagens envolvendo aeroportos.                              |
| tips                 | DOUBLE PRECISION | Valor de gorjeta pago ao motorista.                                             |
| driver_pay           | DOUBLE PRECISION | Valor pago ao motorista pela corrida.                                           |

### 🆕 Quais foram os principais desafios enfrentados durante o desenvolvimento do projeto

A princípio, havia implementado a <a href="https://github.com/leonardosantosrocha/usp-fed-medallion-architecture">primeira etapa do projeto</a> sem utilizar containers, ou seja, havia uma grande concorrência por recursos (memória + processamento) dos processos da minha máquina contra os processos do projeto, o que gerava eventuais gargalos. Com a implementação dos containers, notei que os processos ficaram mais bem isolados e rápidos, uma vez que as imagens criadas possuem apenas as dependências necessárias para rodar o projeto. Durante o processo de adoção dos containers, enfrentei algumas barreiras pois estava utilizando o <a href="https://www.microsoft.com/pt-br/windows/">Windows</a>, porém, depois que migrei para o <a href="https://zorin.com/os/">Zorin OS</a>, notei que as coisas ficaram bem mais tranquilas, em especial, o processo de instalação e configurações do <a href="https://www.docker.com/">Docker</a> e algumas configurações do <a href="VS Code">https://code.visualstudio.com/</a> e dos <a href="https://docs.python.org/3/library/venv.html">ambientes virtuais do Python"</a>.

---
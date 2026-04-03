
from rich import print
import duckdb
import os


def check_number_of_rows_over_a_million(connection, input_path) -> bool:
    """
    Função para verificar se o número de registros em um arquivo é maior ou igual a 1 milhão.
    
    Args:
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se o número de registros for maior ou igual a 1 milhão, False caso contrário.
    """
    
    result = connection.execute(f"SELECT COUNT(*) FROM '{input_path}'").fetchone()[0]
    
    if result >= 1000000:
        print(f"\n[green]Data Quality 1 (volume de registros >= 1M): sucesso, pois o arquivo tem {result} registros.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 1 (volume de registros >= 1M): falha, pois o arquivo tem apenas {result} registros.[/red]")
        return False


def check_expected_schema(connection, input_path) -> bool:
    """
    Função para verificar se o arquivo possui as colunas esperadas.

    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se o arquivo tiver as colunas esperadas, False caso contrário.
    """
    
    expected_columns = ["hvfhs_license_num", "dispatching_base_num", "originating_base_num",
       "request_datetime", "on_scene_datetime", "pickup_datetime",
       "dropoff_datetime", "PULocationID", "DOLocationID", "trip_miles",
       "trip_time", "base_passenger_fare", "tolls", "bcf", "sales_tax",
       "congestion_surcharge", "airport_fee", "tips", "driver_pay",
       "shared_request_flag", "shared_match_flag", "access_a_ride_flag",
       "wav_request_flag", "wav_match_flag", "cbd_congestion_fee"]
    
    result = connection.execute(f"SELECT * FROM '{input_path}' LIMIT 1").fetchdf().columns.to_list()

    missing_columns = list(set(expected_columns).difference(set(result)))

    if result == expected_columns:
        print(f"\n[green]Data Quality 2 (schema esperado): sucesso, pois o arquivo tem as colunas esperadas.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 2 (schema esperado): falha, pois o arquivo não tem as colunas esperadas: {missing_columns}.[/red]")
        return False
    

def check_expected_dtypes(connection, input_path) -> bool:
    """
    Função para verificar se o arquivo possui os dtypes esperados.

    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se o arquivo tiver os dtypes esperados, False caso contrário.
    """

    expected_dtypes = ["str", "str", "str", 
        "datetime64[us]", "datetime64[us]", "datetime64[us]", "datetime64[us]",
        "int32", "int32", "float64", "int64",
        "float64", "float64", "float64", "float64", "float64", "float64", "float64", "float64",
        "str", "str", "str", "str", "str", 
        "float64"
    ]
    
    result = connection.execute(f"SELECT * FROM '{input_path}' LIMIT 1").fetchdf().dtypes.astype(str).to_list()

    missing_dtypes = list(set(expected_dtypes).difference(set(result)))

    if result == expected_dtypes:
        print(f"\n[green]Data Quality 3 (dtypes esperados): sucesso, pois o arquivo tem os dtypes esperados.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 3 (dtypes esperados): falha, pois o arquivo não tem os dtypes esperados: {missing_dtypes}.[/red]")
        return False


def check_percent_of_nulls(connection, input_path) -> bool:
    """
    Função para verificar se o percentual de valores nulos em cada coluna é menor ou igual a 5%.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se o percentual de nulos em cada coluna for menor ou igual a 5%, False caso contrário.
    """

    expected_columns = ["hvfhs_license_num", "dispatching_base_num", "originating_base_num",
       "request_datetime", "on_scene_datetime", "pickup_datetime",
       "dropoff_datetime", "PULocationID", "DOLocationID", "trip_miles",
       "trip_time", "base_passenger_fare", "tolls", "bcf", "sales_tax",
       "congestion_surcharge", "airport_fee", "tips", "driver_pay",
       "shared_request_flag", "shared_match_flag", "access_a_ride_flag",
       "wav_request_flag", "wav_match_flag", "cbd_congestion_fee"]

    percentual_nulls = [f"SUM(CASE WHEN {col} IS NULL THEN 1.00 ELSE 0.00 END) * 100.0 / COUNT(*) AS {col}" for col in expected_columns]

    query = f"""SELECT {", ".join(percentual_nulls)} FROM '{input_path}'"""

    result = connection.execute(query).fetchdf().to_dict(orient="records")[0]

    over_five_percent = {column: percentual for column, percentual in result.items() if percentual > 5.0}

    if not over_five_percent :
        print("\n[green]Data Quality 4 (percentual de nulos): sucesso, pois nenhuma coluna possui mais de 5% de nulos.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 4 (percentual de nulos): falha, pois as colunas {list(over_five_percent.keys())} possuem mais de 5% de nulos.[/red]")
        return False


def check_pickup_before_request(connection, input_path) -> bool:
    """
    Função para verificar se há registros com pickup_datetime anterior a request_datetime.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se não houver registros com pickup_datetime anterior a request_datetime, False caso contrário.
    """

    query = f"""SELECT SUM(CASE WHEN pickup_datetime < request_datetime THEN 1 ELSE 0 END) AS pickup_before_request FROM '{input_path}'"""

    result = connection.execute(query).fetchone()[0]

    if result == 0:
        print("\n[green]Data Quality 5 (embarque antes da solicitação): sucesso, pois não há registros com pickup antes do request.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 5 (embarque antes da solicitação): falha, pois há {result} registros com pickup antes do request.[/red]")
        return False
    

def check_dropoff_before_pickup(connection, input_path) -> bool:
    """
    Função para verificar se há registros com dropoff_datetime anterior a pickup_datetime.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se não houver registros com dropoff_datetime anterior a pickup_datetime, False caso contrário.
    """
    
    query = f"""SELECT SUM(CASE WHEN dropoff_datetime < pickup_datetime THEN 1 ELSE 0 END) AS dropoff_before_pickup FROM '{input_path}'"""

    result = connection.execute(query).fetchone()[0]

    if result == 0:
        print("\n[green]Data Quality 6 (desembarque antes do embarque): sucesso, pois não há registros com dropoff antes do pickup.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 6 (desembarque antes do embarque): falha, pois há {result} registros com dropoff antes do pickup.[/red]")
        return False


def check_travel_time_less_than_zero(connection, input_path) -> bool:
    """
    Função para verificar se há registros com trip_time menor que zero.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se não houver registros com trip_time menor que zero, False caso contrário.
    """

    query = f"""SELECT SUM(CASE WHEN trip_time < 0 THEN 1 ELSE 0 END) AS negative_trip_time FROM '{input_path}'"""

    result = connection.execute(query).fetchone()[0]

    if result == 0:
        print("\n[green]Data Quality 7 (tempo de viagem negativo): sucesso, pois não há registros com tempo de viagem negativo.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 7 (tempo de viagem negativo): falha, pois há {result} registros com tempo de viagem negativo.[/red]")
        return False


def check_numerical_columns_consistency(connection, input_path) -> bool:
    """
    Função para verificar se há registros com valores inconsistentes (menores que zero) em colunas numéricas.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
    
    Returns:
        bool: True se não houver registros com valores inconsistentes em colunas numéricas, False caso contrário.
    """

    query = f"""
        SELECT 
            SUM(CASE WHEN trip_miles < 0 THEN 1 ELSE 0 END) AS negative_trip_miles,
            SUM(CASE WHEN base_passenger_fare < 0 THEN 1 ELSE 0 END) AS negative_base_passenger_fare,
            SUM(CASE WHEN tolls < 0 THEN 1 ELSE 0 END) AS negative_tolls,
            SUM(CASE WHEN bcf < 0 THEN 1 ELSE 0 END) AS negative_bcf,
            SUM(CASE WHEN sales_tax < 0 THEN 1 ELSE 0 END) AS negative_sales_tax,
            SUM(CASE WHEN congestion_surcharge < 0 THEN 1 ELSE 0 END) AS negative_congestion_surcharge,
            SUM(CASE WHEN airport_fee < 0 THEN 1 ELSE 0 END) AS negative_airport_fee,
            SUM(CASE WHEN tips < 0 THEN 1 ELSE 0 END) AS negative_tips,
            SUM(CASE WHEN driver_pay < 0 THEN 1 ELSE 0 END) AS negative_driver_pay
        FROM 
            '{input_path}'
    """

    result = connection.execute(query).fetchdf().to_dict(orient="records")[0]

    inconsistent_columns = {column: count for column, count in result.items() if count > 0}

    if not inconsistent_columns:
        print("\n[green]Data Quality 8 (consistência de colunas numéricas): sucesso, pois não há registros com valores inconsistentes em colunas numéricas.[/green]")
        return True
    else:
        print(f"\n[red]Data Quality 8 (consistência de colunas numéricas): falha, pois há registros com valores inconsistentes em colunas numéricas: {list(inconsistent_columns.keys())}.[/red]")
        return False


def check_outliers_in_numerical_columns(connection, input_path, multiplier=1.5) -> bool:
    """
    Função para verificar outliers em colunas numéricas usando IQR (intervalo interquartil), com thresholds específicos por coluna.
    
    Args:        
        connection: Conexão com o banco de dados DuckDB.
        input_path: Caminho do arquivo a ser verificado.
        multiplier: Multiplicador para o cálculo do IQR (default é 1.5, mas pode ser ajustado para ser mais ou menos rigoroso na detecção de outliers).
    
    Returns:        
        bool: True se não houver registros com valores extremos em colunas numéricas, False caso contrário.
    """

    numeric_columns = [
        "trip_miles", "trip_time", "base_passenger_fare", "tolls", "bcf",
        "sales_tax", "congestion_surcharge", "airport_fee", "tips",
        "driver_pay", "cbd_congestion_fee"
    ]

    thresholds = {
        "trip_miles": 5.0,
        "trip_time": 5.0,
        "tips": 3.0,
        "default": 1.0
    }

    results = {}

    for column in numeric_columns:
        query = f"""
        WITH stats AS 
        (
            SELECT 
                quantile_cont({column}, 0.25) AS q1,
                quantile_cont({column}, 0.75) AS q3
            FROM 
                '{input_path}'
            WHERE 
                {column} IS NOT NULL
        )
        SELECT 
            CASE 
                WHEN COUNT({column}) = 0 THEN 0
                ELSE COUNT(*) FILTER (
                    WHERE {column} < q1 - {multiplier} * (q3 - q1)
                       OR {column} > q3 + {multiplier} * (q3 - q1)
                ) * 100.0 / COUNT({column})
            END AS pct_outliers
        FROM 
            '{input_path}', stats
        WHERE 
            {column} IS NOT NULL
        """

        pct_outliers = connection.execute(query).fetchone()[0] or 0.0

        results[column] = pct_outliers

    cols_com_outliers = {
        col: pct for col, pct in results.items()
        if pct > thresholds.get(col, thresholds["default"])
    }

    outliers_list = [f"{col}: {pct:.2f}% (threshold: {thresholds.get(col, thresholds['default'])}%)" for col, pct in cols_com_outliers.items()]

    if not cols_com_outliers:
        print("\n[green]Data Quality 9 (outliers em colunas numéricas): sucesso, pois não há registros com valores extremos em colunas numéricas.[/green]")
        return True

    print(f"\n[red]Data Quality 9 (outliers em colunas numéricas): falha, pois há registros com valores extremos em colunas numéricas: {outliers_list}.[/red]")
    return False


def check_tips_without_fare(connection, input_path, threshold=1.0) -> bool:
    """
    Função para verificar se há registros com gorjeta (tips > 0) sem tarifa base (base_passenger_fare = 0 ou NULL).

    Args:
        connection: Conexão com o DuckDB
        input_path: Caminho do arquivo
        threshold: Percentual máximo aceitável de inconsistência
    
    Returns:
        bool: True se dentro do limite, False caso contrário
    """

    query = f"""
    SELECT 
        CASE 
            WHEN COUNT(*) = 0 THEN 0
            ELSE COUNT(*) FILTER (
                WHERE tips > 0
                  AND (base_passenger_fare = 0 OR base_passenger_fare IS NULL)
            ) * 100.0 / COUNT(*)
        END AS pct_inconsistente
    FROM '{input_path}'
    """

    pct_inconsistente = connection.execute(query).fetchone()[0] or 0.0

    if pct_inconsistente <= threshold:
        print(f"\n[green]Data Quality 10 (gorjetas sem tarifa base): sucesso, pois o percentual de inconsistências ({pct_inconsistente:.2f}%) está dentro do limite aceitável ({threshold}%).[/green]")
        return True

    print(f"\n[red]Data Quality 10 (gorjetas sem tarifa base): falha, pois o percentual de inconsistências ({pct_inconsistente:.2f}%) está acima do limite aceitável ({threshold}%).[/red]")
    return False


def main():
    """
    Função principal para executar as verificações de qualidade em todos os arquivos da pasta 0-sor. 
    Ela percorre cada arquivo, executa as funções de verificação e imprime os resultados no console usando a biblioteca Rich para formatação.
    """

    connection = duckdb.connect()
    
    sor_files_list = os.listdir("../data/0-sor")
    sor_files_list.remove("tb-sor-taxi-zone-lookup.csv")
    sor_files_list.sort()

    for sor_file in sor_files_list:
        
        print(f"\n[white]Executando verificações de qualidade para o arquivo {sor_file.replace('.parquet', '')[-7:]}...[/white]")

        input_path = f"../data/0-sor/{sor_file}"
        
        check_number_of_rows_over_a_million(connection, input_path)

        check_expected_schema(connection, input_path)

        check_expected_dtypes(connection, input_path)

        check_percent_of_nulls(connection, input_path)

        check_pickup_before_request(connection, input_path)

        check_dropoff_before_pickup(connection, input_path)

        check_travel_time_less_than_zero(connection, input_path)

        check_numerical_columns_consistency(connection, input_path)

        check_outliers_in_numerical_columns(connection, input_path)

        check_tips_without_fare(connection, input_path)


if __name__ == "__main__":
    main()


from rich import print
import duckdb
import os
import subprocess


def extract_data_from_sor(input_path, output_path) -> None:  
    """
    Função para extrair uma amostra de 5% dos dados brutos da camada SOR, 
    utilizando a função hash para garantir a aleatoriedade da amostra, 
    e armazenar os arquivos resultantes no diretório da camada SOT.

    Args:
        input_path (str): Caminho do diretório onde estão armazenados os arquivos da camada SOR.
        output_path (str): Caminho do diretório onde os arquivos de amostra da camada SOT serão armazenados.
    
    Returns:
        None
    """

    connection = duckdb.connect()

    sor_files_list = os.listdir(input_path)
    sor_files_list.remove("tb-sor-taxi-zone-lookup.csv")
    sor_files_list.sort()

    for sor_file in sor_files_list:
        
        filename = os.path.basename(sor_file)
        
        query = f"""
        COPY 
        (
            SELECT 
                *
            FROM 
                read_parquet("{input_path}/{sor_file}", union_by_name=true)
            WHERE 
                hash(request_datetime) % 100 < 5
        )
        TO "{output_path}/sample-{filename}" (FORMAT "parquet", COMPRESSION "snappy");
        """
        
        year = sor_file.replace('.parquet', '').split('-')[5]
        month = sor_file.replace('.parquet', '').split('-')[6]

        try:
            connection.execute(query)
            print(f"\n[green]Amostra de 5% do arquivo {year}-{month} foi armazenada no diretório ../data/1-sot/ com sucesso...[/green]")
        except Exception as e:
            print(f"\n[red]Erro ao gerar a amostra do arquivo {year}-{month}: {e}.[/red]")

    connection.close()


def transform_and_load_data_to_sot(input_path, output_path) -> None:
    """
    Função para unificar as amostras de 5% dos dados brutos da camada SOR, 
    realizar as transformações necessárias para a construção da camada SOT, 
    e armazenar o arquivo resultante no diretório da camada SOT.
    
    Args:
        input_path: Caminho do diretório onde estão armazenados os arquivos de amostra da camada SOT.
        output_path: Caminho do diretório onde o arquivo unificado e transformado da camada SOT será armazenado.

    Returns:
        None
    """

    connection = duckdb.connect()

    sample_files_list = os.listdir(input_path.replace('*.parquet', ''))
    sample_files_list.sort()

    start_year_and_month = sample_files_list[0].replace('.parquet', '')[-7:]
    end_year_and_month = sample_files_list[-1].replace('.parquet', '')[-7:]

    query = f"""
    COPY
    (
        WITH tb_source AS 
        (
            SELECT
                CAST(hvfhs_license_num AS VARCHAR) AS hvfhs_license_num,
                CAST(dispatching_base_num AS VARCHAR) AS dispatching_base_num,
                CAST(originating_base_num AS VARCHAR) AS originating_base_num,
                
                CAST(request_datetime AS TIMESTAMP) AS request_datetime,
                CAST(on_scene_datetime AS TIMESTAMP) AS on_scene_datetime,
                CAST(pickup_datetime AS TIMESTAMP) AS pickup_datetime,
                CAST(dropoff_datetime AS TIMESTAMP) AS dropoff_datetime,
                
                CAST(PULocationID AS INTEGER) AS PULocationID,
                CAST(DOLocationID AS INTEGER) AS DOLocationID,
                
                CAST(trip_miles AS DOUBLE) AS trip_miles,
                
                CAST(trip_time AS BIGINT) AS trip_time,
                
                CAST(base_passenger_fare AS DOUBLE) AS base_passenger_fare,
                CAST(tolls AS DOUBLE) AS tolls,
                CAST(bcf AS DOUBLE) AS bcf,
                CAST(sales_tax AS DOUBLE) AS sales_tax,
                CAST(congestion_surcharge AS DOUBLE) AS congestion_surcharge,
                CAST(airport_fee AS DOUBLE) AS airport_fee,
                CAST(tips AS DOUBLE) AS tips,
                CAST(driver_pay AS DOUBLE) AS driver_pay,
                
                CAST(shared_request_flag AS VARCHAR) AS shared_request_flag,
                CAST(shared_match_flag AS VARCHAR) AS shared_match_flag,
                CAST(access_a_ride_flag AS VARCHAR) AS access_a_ride_flag,
                CAST(wav_request_flag AS VARCHAR) AS wav_request_flag,
                CAST(wav_match_flag AS VARCHAR) AS wav_match_flag,
                
                CAST(cbd_congestion_fee AS DOUBLE) AS cbd_congestion_fee
            FROM 
                read_parquet('{input_path}')
            WHERE
                CAST(request_datetime AS TIMESTAMP) >= DATE '{start_year_and_month}-01'
                AND CAST(request_datetime AS TIMESTAMP) < DATE '{end_year_and_month}-01' + INTERVAL '1 month'
        ),

        tb_iqr AS
        (
            SELECT
                quantile_cont(trip_miles, 0.25) AS q1_trip_miles,
                quantile_cont(trip_miles, 0.75) AS q3_trip_miles,
                
                quantile_cont(trip_time, 0.25) AS q1_trip_time,
                quantile_cont(trip_time, 0.75) AS q3_trip_time,
                
                quantile_cont(base_passenger_fare, 0.25) AS q1_base_fare,
                quantile_cont(base_passenger_fare, 0.75) AS q3_base_fare,
                
                quantile_cont(tolls, 0.25) AS q1_tolls,
                quantile_cont(tolls, 0.75) AS q3_tolls,
                
                quantile_cont(bcf, 0.25) AS q1_bcf,
                quantile_cont(bcf, 0.75) AS q3_bcf,
                
                quantile_cont(sales_tax, 0.25) AS q1_sales_tax,
                quantile_cont(sales_tax, 0.75) AS q3_sales_tax,
                
                quantile_cont(congestion_surcharge, 0.25) AS q1_congestion,
                quantile_cont(congestion_surcharge, 0.75) AS q3_congestion,
                
                quantile_cont(airport_fee, 0.25) AS q1_airport_fee,
                quantile_cont(airport_fee, 0.75) AS q3_airport_fee,
                
                quantile_cont(tips, 0.25) AS q1_tips,
                quantile_cont(tips, 0.75) AS q3_tips,
                
                quantile_cont(driver_pay, 0.25) AS q1_driver_pay,
                quantile_cont(driver_pay, 0.75) AS q3_driver_pay,
                
                quantile_cont(cbd_congestion_fee, 0.25) AS q1_cbd,
                quantile_cont(cbd_congestion_fee, 0.75) AS q3_cbd
            FROM 
                tb_source
        ),

        tb_sot AS
        (
            SELECT 
                tb_source.*
            FROM 
                tb_source
            CROSS JOIN 
                tb_iqr
            WHERE
                -- Data Quality 4: percentual de nulos
                hvfhs_license_num IS NOT NULL AND
                dispatching_base_num IS NOT NULL AND
                originating_base_num IS NOT NULL AND
                request_datetime IS NOT NULL AND
                pickup_datetime IS NOT NULL AND
                dropoff_datetime IS NOT NULL AND
                PULocationID IS NOT NULL AND
                DOLocationID IS NOT NULL AND
                trip_miles IS NOT NULL AND
                trip_time IS NOT NULL AND
                base_passenger_fare IS NOT NULL AND
                driver_pay IS NOT NULL
                
                -- Data Quality 5: embarque antes da solicitação
                AND pickup_datetime >= request_datetime
                
                -- Data Quality 6: desembarque antes do embarque
                AND dropoff_datetime >= pickup_datetime
                
                -- Data Quality 7: tempo de viagem negativo
                AND trip_time >= 0
                
                -- Data Quality 8: consistência de colunas numéricas
                AND trip_miles >= 0
                AND base_passenger_fare >= 0
                AND tolls >= 0
                AND bcf >= 0
                AND sales_tax >= 0
                AND congestion_surcharge >= 0
                AND airport_fee >= 0
                AND tips >= 0
                AND driver_pay >= 0

                -- Data Quality 9: outliers em colunas numéricas
                AND trip_miles BETWEEN q1_trip_miles - 1.5 * (q3_trip_miles - q1_trip_miles) AND q3_trip_miles + 1.5 * (q3_trip_miles - q1_trip_miles)
                AND trip_time BETWEEN q1_trip_time - 1.5 * (q3_trip_time - q1_trip_time) AND q3_trip_time + 1.5 * (q3_trip_time - q1_trip_time)
                AND base_passenger_fare BETWEEN q1_base_fare - 1.5 * (q3_base_fare - q1_base_fare) AND q3_base_fare + 1.5 * (q3_base_fare - q1_base_fare)
                AND tolls BETWEEN q1_tolls - 1.5 * (q3_tolls - q1_tolls) AND q3_tolls + 1.5 * (q3_tolls - q1_tolls)
                AND bcf BETWEEN q1_bcf - 1.5 * (q3_bcf - q1_bcf) AND q3_bcf + 1.5 * (q3_bcf - q1_bcf)
                AND sales_tax BETWEEN q1_sales_tax - 1.5 * (q3_sales_tax - q1_sales_tax) AND q3_sales_tax + 1.5 * (q3_sales_tax - q1_sales_tax)
                AND congestion_surcharge BETWEEN q1_congestion - 1.5 * (q3_congestion - q1_congestion) AND q3_congestion + 1.5 * (q3_congestion - q1_congestion)
                AND airport_fee BETWEEN q1_airport_fee - 1.5 * (q3_airport_fee - q1_airport_fee) AND q3_airport_fee + 1.5 * (q3_airport_fee - q1_airport_fee)
                AND tips BETWEEN q1_tips - 1.5 * (q3_tips - q1_tips) AND q3_tips + 1.5 * (q3_tips - q1_tips)
                AND driver_pay BETWEEN q1_driver_pay - 1.5 * (q3_driver_pay - q1_driver_pay) AND q3_driver_pay + 1.5 * (q3_driver_pay - q1_driver_pay)
                AND cbd_congestion_fee BETWEEN q1_cbd - 1.5 * (q3_cbd - q1_cbd) AND q3_cbd + 1.5 * (q3_cbd - q1_cbd)
                
                -- Data Quality 10: gorjetas sem tarifa base
                AND NOT (tips > 0 AND (base_passenger_fare = 0 OR base_passenger_fare IS NULL))
        )

        SELECT * FROM tb_sot
    )
    TO "{output_path}" (FORMAT "parquet", COMPRESSION "snappy");
    """

    try:
        connection.execute(query)
        print(f"\n[green]Amostras de {start_year_and_month} a {end_year_and_month} foram unificadas, transformadas e armazenadas no diretório ../data/1-sot/ com sucesso...[/green]")
    except Exception as e:
        print(f"\n[red]Erro durante o processo de unificação, transformação e armazenamento das amostras...[/red]")

    connection.close()


def main():
    """
    Função principal para orquestrar a execução das funções de extração, transformação e carga dos dados da camada SOT.
    """

    extract_data_from_sor(input_path="../data/0-sor", output_path="../data/1-sot")

    transform_and_load_data_to_sot(input_path="../data/1-sot/*.parquet", output_path="../data/1-sot/tb-sot-fhvhv-trip-data.parquet")

    subprocess.run(
        "rm -f ../data/1-sot/sample*",
        shell=True,
        check=True,
        executable="/bin/bash"
    )


if __name__ == "__main__":
    main()


from dotenv import load_dotenv
from rich import print
import duckdb
import os


QUERY_CREATE_TB_DIM_DATETIME = """
    DROP TABLE IF EXISTS pg.public.tb_dim_datetime;

    CREATE TABLE pg.public.tb_dim_datetime 
    (
        datetime_id TIMESTAMP,
        year INT,
        month INT,
        day INT,
        hour INT,
        weekday INT
    );
"""

QUERY_CREATE_TB_DIM_LOCATION = """
    DROP TABLE IF EXISTS pg.public.tb_dim_location;

    CREATE TABLE pg.public.tb_dim_location 
    (
        location_id INT,
        zone VARCHAR,
        borough VARCHAR,
        service_zone VARCHAR
    );
"""

QUERY_CREATE_TB_DIM_HVFHS_LICENSE = """
    DROP TABLE IF EXISTS pg.public.tb_dim_hvfhs_license;

    CREATE TABLE pg.public.tb_dim_hvfhs_license 
    (
        hvfhs_license_num VARCHAR,
        company_name VARCHAR
    );
"""

QUERY_CREATE_TB_DIM_BASE = """
    DROP TABLE IF EXISTS pg.public.tb_dim_base;

    CREATE TABLE pg.public.tb_dim_base 
    (
        base_num VARCHAR
    );
"""

QUERY_CREATE_TB_FACT_TRIP = """
    DROP TABLE IF EXISTS pg.public.tb_fact_trip;

    CREATE TABLE pg.public.tb_fact_trip 
    (
        hvfhs_license_num VARCHAR,
        dispatching_base_num VARCHAR,
        originating_base_num VARCHAR,

        request_datetime TIMESTAMP,
        pickup_datetime TIMESTAMP,
        dropoff_datetime TIMESTAMP,

        pulocationid INT,
        dolocationid INT,

        trip_miles DOUBLE PRECISION,
        trip_time BIGINT,
        base_passenger_fare DOUBLE PRECISION,
        tolls DOUBLE PRECISION,
        bcf DOUBLE PRECISION,
        sales_tax DOUBLE PRECISION,
        congestion_surcharge DOUBLE PRECISION,
        airport_fee DOUBLE PRECISION,
        tips DOUBLE PRECISION,
        driver_pay DOUBLE PRECISION
    );
"""

QUERY_INSERT_TB_DIM_DATETIME = """
    INSERT INTO pg.public.tb_dim_datetime
    SELECT DISTINCT
        dt AS datetime_id,
        EXTRACT(YEAR FROM dt) AS year,
        EXTRACT(MONTH FROM dt) AS month,
        EXTRACT(DAY FROM dt) AS day,
        EXTRACT(HOUR FROM dt) AS hour,
        EXTRACT(DOW FROM dt) AS weekday
    FROM 
    (
        SELECT request_datetime AS dt FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
        UNION
        SELECT pickup_datetime AS dt FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
        UNION
        SELECT dropoff_datetime AS dt FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
    ) t
    WHERE dt IS NOT NULL;
"""

QUERY_INSERT_TB_DIM_LOCATION = f"""
    INSERT INTO pg.public.tb_dim_location
    SELECT DISTINCT
        z.LocationID AS location_id,
        z.Zone AS zone,
        z.Borough AS borough,
        z.service_zone
    FROM 
        read_csv_auto('../data/0-sor/tb-sor-taxi-zone-lookup.csv') z;
"""

QUERY_INSERT_TB_DIM_HVFHS_LICENSE = """
    INSERT INTO pg.public.tb_dim_hvfhs_license
    SELECT DISTINCT
        hvfhs_license_num,
        CASE
            WHEN hvfhs_license_num = 'HV0002' THEN 'Juno'
            WHEN hvfhs_license_num = 'HV0003' THEN 'Uber'
            WHEN hvfhs_license_num = 'HV0004' THEN 'Via'
            WHEN hvfhs_license_num = 'HV0005' THEN 'Lyft'
            ELSE 'Unknown'
        END AS company_name
    FROM 
        read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
    WHERE 
        hvfhs_license_num IS NOT NULL;
"""

QUERY_INSERT_TB_DIM_BASE = """
    INSERT INTO pg.public.tb_dim_base
    SELECT DISTINCT dispatching_base_num AS base_num
    FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
    WHERE dispatching_base_num IS NOT NULL

    UNION

    SELECT DISTINCT originating_base_num
    FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet')
    WHERE originating_base_num IS NOT NULL;
"""

QUERY_INSERT_TB_FACT_TRIP = """
    INSERT INTO pg.public.tb_fact_trip (
        hvfhs_license_num,
        dispatching_base_num,
        originating_base_num,
        request_datetime,
        pickup_datetime,
        dropoff_datetime,
        pulocationid,
        dolocationid,
        trip_miles,
        trip_time,
        base_passenger_fare,
        tolls,
        bcf,
        sales_tax,
        congestion_surcharge,
        airport_fee,
        tips,
        driver_pay
    )
    SELECT
        hvfhs_license_num,
        dispatching_base_num,
        originating_base_num,
        request_datetime,
        pickup_datetime,
        dropoff_datetime,
        pulocationid,
        dolocationid,
        trip_miles,
        trip_time,
        base_passenger_fare,
        tolls,
        bcf,
        sales_tax,
        congestion_surcharge,
        airport_fee,
        tips,
        driver_pay
    FROM read_parquet('../data/1-sot/tb-sot-fhvhv-trip-data.parquet');
"""


def main():
    
    load_dotenv()

    connection = duckdb.connect()
    connection.execute("INSTALL postgres;")
    connection.execute("LOAD postgres;")
    connection_string = (
        f"host={os.getenv('POSTGRES_HOST')} "
        f"dbname={os.getenv('POSTGRES_DB')} "
        f"user={os.getenv('POSTGRES_USER')} "
        f"password={os.getenv('POSTGRES_PASSWORD')} "
        f"port={os.getenv('POSTGRES_PORT')}"
    )
    connection.execute(f"""ATTACH '{connection_string}' AS pg (TYPE postgres);""")
    print(f"\n[green]O container da aplicação se conectou com sucesso ao container de banco de dados...[/green]")


    try:
        connection.execute(QUERY_CREATE_TB_DIM_DATETIME)
        print("\n[green]Tabela tb_dim_datetime criada com sucesso.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao criar tabela tb_dim_datetime: {e}[/red]")

    try:
        connection.execute(QUERY_INSERT_TB_DIM_DATETIME)
        print("\n[green]Dados inseridos com sucesso na tabela tb_dim_datetime.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao inserir dados na tabela tb_dim_datetime: {e}[/red]")

    try:
        connection.execute(QUERY_CREATE_TB_DIM_LOCATION)
        print("\n[green]Tabela tb_dim_location criada com sucesso.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao criar tabela tb_dim_location: {e}[/red]")

    try:
        connection.execute(QUERY_INSERT_TB_DIM_LOCATION)
        print("\n[green]Dados inseridos com sucesso na tabela tb_dim_location.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao inserir dados na tabela tb_dim_location: {e}[/red]")

    try:
        connection.execute(QUERY_CREATE_TB_DIM_HVFHS_LICENSE)
        print("\n[green]Tabela tb_dim_hvfhs_license criada com sucesso.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao criar tabela tb_dim_hvfhs_license: {e}[/red]")

    try:
        connection.execute(QUERY_INSERT_TB_DIM_HVFHS_LICENSE)
        print("\n[green]Dados inseridos com sucesso na tabela tb_dim_hvfhs_license.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao inserir dados na tabela tb_dim_hvfhs_license: {e}[/red]")

    try:
        connection.execute(QUERY_CREATE_TB_DIM_BASE)
        print("\n[green]Tabela tb_dim_base criada com sucesso.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao criar tabela tb_dim_base: {e}[/red]")

    try:
        connection.execute(QUERY_INSERT_TB_DIM_BASE)
        print("\n[green]Dados inseridos com sucesso na tabela tb_dim_base.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao inserir dados na tabela tb_dim_base: {e}[/red]")

    try:
        connection.execute(QUERY_CREATE_TB_FACT_TRIP)
        print("\n[green]Tabela tb_fact_trip criada com sucesso.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao criar tabela tb_fact_trip: {e}[/red]")

    try:
        connection.execute(QUERY_INSERT_TB_FACT_TRIP)
        print("\n[green]Dados inseridos com sucesso na tabela tb_fact_trip.[/green]")
    except Exception as e:
        print(f"\n[red]Erro ao inserir dados na tabela tb_fact_trip: {e}[/red]")


if __name__ == "__main__":    
    main()

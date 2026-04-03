
from rich import print
import requests


def years_and_months_between_two_dates(start_date_extraction, end_date_extraction) -> list:
    """
    Função para gerar uma lista de anos e meses entre duas datas no formato "AAAAMM".

    Args:
        start_date_extraction: Data de início da extração no formato "AAAAMM".
        end_date_extraction: Data de fim da extração no formato "AAAAMM".
    
    Returns:
        list: Lista de anos e meses entre as duas datas no formato "AAAA-MM".
    """

    years_and_months_list = []
    
    while start_date_extraction <= end_date_extraction:

        if start_date_extraction[4:] <= "12":
            years_and_months_list.append(start_date_extraction[:4] + "-" + start_date_extraction[4:])
            start_date_extraction = str(int(start_date_extraction) + 1)
        else:
            start_date_extraction = str(int(start_date_extraction[:4]) + 1) + "01"

    return years_and_months_list


def extract_data_from_data_source(url_from_data_source, period=None, trip_data=True) -> None:
    """
    Função para extrair os dados brutos da fonte de dados e armazenar em um diretório local.
    
    Args:
        url_from_data_source: URL da fonte de dados para extração dos dados brutos.
        period: Período referente aos dados a serem extraídos, no formato "AAAA-MM".

    Returns:
        str: Mensagem de sucesso ou erro na extração dos dados.
    """

    file_name = f"../data/0-sor/tb-sor-fhvhv-trip-data-{period}.parquet" if trip_data else f"../data/0-sor/tb-sor-taxi-zone-lookup.csv" 

    response = requests.get(url_from_data_source)

    if response.status_code == 200:        
        with open(file_name, "wb") as file:
            file.write(response.content)
        if trip_data:
            print(f"\n[green]Arquivo com dados referentes a {period} foi armazenado no diretório ../data/0-sor/ com sucesso...[/green]")
        else:
            print(f"\n[green]Arquivo tb-sor-taxi-zone-lookup foi armazenado no diretório ../data/0-sor/ com sucesso...[/green]")
    else:
        if trip_data:
            print(f"\n[red]Erro {response.status_code} ao capturar o arquivo referente a {period}...[/red]")
        else:
            print(f"\n[red]Erro {response.status_code} ao capturar o arquivo tb-sor-taxi-zone-lookup...[/red]")


def main():
    """
    Função principal para orquestrar a extração dos dados brutos da fonte de dados e armazenar em um diretório local.
    """

    start_date_extraction = "202501"
    end_date_extraction = "202512"

    if start_date_extraction > end_date_extraction:
        raise Exception("\n[red]Erro: A data de início da extração precisa ser obrigatóriamente menor que a data de fim da extração.[/red]")

    years_and_months_list = years_and_months_between_two_dates(start_date_extraction, end_date_extraction)

    url_from_trip_data_source = r"https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_{}.parquet"

    for item in years_and_months_list:
        extract_data_from_data_source(url_from_trip_data_source.format(item), item, trip_data=True)

    url_from_taxi_zone_lokuup_data_source = r"https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

    extract_data_from_data_source(url_from_taxi_zone_lokuup_data_source, None, trip_data=False)
        

if __name__ == "__main__":
    main()

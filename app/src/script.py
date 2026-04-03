from rich import print
import subprocess


print("\n\n[white]0. Cria raiz de diretórios ../data para armazenamento das camadas SOR, SOT e SPEC.[/white]")

subprocess.run(
    "rm -rf ../data && "
    "mkdir ../data && "
    "mkdir ../data/0-sor && "
    "mkdir ../data/1-sot && "
    "mkdir ../data/2-spec && "
    "echo -e '\n\033[0;32mRaiz de diretórios criada com sucesso...\n\n|___ data/\n  |___ 0-sor/\n  |___ 1-sot/\n  |___ 2-spec/\033[0m'",
    shell=True,
    check=True,
    executable="/bin/bash"
)


print("\n\n[white]1. Executa o script de ingestão dos dados brutos para a camada SOR.[/white]")

subprocess.run(
    "python3 ../../app/src/0-sor/script.py",
    shell=True,
    check=True,
    executable="/bin/bash"
)


print("\n\n[white]2. Executa o script de qualidade dos dados da camada SOR.[/white]")

subprocess.run(
    "python3 src/quality.py",
    shell=True,
    check=True,
    executable="/bin/bash"
)


print("\n\n[white]3. Executa o script de transformação dos dados da camada SOR para a camada SOT.[/white]")

subprocess.run(
    "python3 ../../app/src/1-sot/script.py",
    shell=True,
    check=True,
    executable="/bin/bash"
)


print("\n\n[white]4. Executa o script de transformação dos dados da camada SOT para a camada SPEC.[/white]")

subprocess.run(
    "python3 ../../app/src/2-spec/script.py",
    shell=True,
    check=True,
    executable="/bin/bash"
)


exit(0)

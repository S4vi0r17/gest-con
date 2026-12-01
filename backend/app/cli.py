"""Comandos de administración. Uso: docker compose exec api python -m app.cli <comando>"""

import argparse

from .db import inicializar_esquema
from .indexacion import reindexar


def main() -> None:
    parser = argparse.ArgumentParser(prog='python -m app.cli')
    comandos = parser.add_subparsers(dest='comando', required=True)
    comandos.add_parser('init-db', help='crea la extensión pgvector y las tablas')
    comandos.add_parser('reindexar', help='sincroniza la base con el corpus; solo reprocesa lo que cambió')
    args = parser.parse_args()

    if args.comando == 'init-db':
        inicializar_esquema()
        print('Esquema aplicado.')
    elif args.comando == 'reindexar':
        for clave, valor in reindexar().items():
            print(f'{clave.replace("_", " ").capitalize()}: {valor}')


if __name__ == '__main__':
    main()

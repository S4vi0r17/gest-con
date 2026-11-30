"""Comandos de administración. Uso: docker compose exec api python -m app.cli <comando>"""

import argparse

from .db import inicializar_esquema


def main() -> None:
    parser = argparse.ArgumentParser(prog='python -m app.cli')
    comandos = parser.add_subparsers(dest='comando', required=True)
    comandos.add_parser('init-db', help='crea la extensión pgvector y las tablas')
    args = parser.parse_args()

    if args.comando == 'init-db':
        inicializar_esquema()
        print('Esquema aplicado.')


if __name__ == '__main__':
    main()

from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
from base import OUT
from consolidacao.tabelas import package

if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('pastas',type=Path,nargs='+')
    args=cli.parse_args()
    dest=OUT/('consolidado-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    package(args.pastas,dest)
    print(dest)


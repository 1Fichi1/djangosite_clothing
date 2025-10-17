import subprocess
from datetime import datetime
from pathlib import Path
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Создает SQL-бэкап PostgreSQL с помощью pg_dump'

    def add_arguments(self, parser):
        parser.add_argument('--out', default=f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.sql')

    def handle(self, *args, **options):
        out = Path(options['out']).resolve()
        cmd = [
            'pg_dump',
            '-h', settings.DATABASES['default']['HOST'],
            '-p', settings.DATABASES['default']['PORT'],
            '-U', settings.DATABASES['default']['USER'],
            settings.DATABASES['default']['NAME'],
            '-F', 'p',
            '-f', str(out)
        ]
        self.stdout.write(' '.join(cmd))
        try:
            subprocess.run(cmd, check=True)
            self.stdout.write(self.style.SUCCESS(f'Бэкап создан: {out}'))
        except Exception as e:
            self.stderr.write(str(e))



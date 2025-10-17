import subprocess
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings


class Command(BaseCommand):
    help = 'Восстанавливает PostgreSQL из SQL дампа (pg_restore/psql)'

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='Путь к sql дампу')

    def handle(self, *args, **options):
        path = Path(options['file']).resolve()
        if not path.exists():
            raise CommandError('Дамп не найден')
        cmd = [
            'psql',
            '-h', settings.DATABASES['default']['HOST'],
            '-p', settings.DATABASES['default']['PORT'],
            '-U', settings.DATABASES['default']['USER'],
            '-d', settings.DATABASES['default']['NAME'],
            '-f', str(path)
        ]
        self.stdout.write(' '.join(cmd))
        try:
            subprocess.run(cmd, check=True)
            self.stdout.write(self.style.SUCCESS('Восстановление завершено'))
        except Exception as e:
            self.stderr.write(str(e))



from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


class Command(BaseCommand):
    help = 'Создает базовые роли (Админ/Менеджер/Пользователь) и назначает права'

    def handle(self, *args, **options):
        roles = {
            'admin': {
                'permissions': Permission.objects.all(),
            },
            'manager': {
                'permissions': Permission.objects.filter(codename__in=[
                    'add_product', 'change_product', 'view_product', 'delete_product',
                    'view_order', 'change_order', 'view_category', 'change_category', 'add_category'
                ])
            },
            'user': {
                'permissions': Permission.objects.filter(codename__in=[
                    'view_product', 'view_category', 'add_productreview', 'view_productreview'
                ])
            }
        }

        for role_name, data in roles.items():
            group, _ = Group.objects.get_or_create(name=role_name)
            group.permissions.set(data['permissions'])
            self.stdout.write(self.style.SUCCESS(f'Роль {role_name} обновлена'))



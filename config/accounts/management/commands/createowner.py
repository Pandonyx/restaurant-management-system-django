from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from restaurant.models import Restaurant

class Command(BaseCommand):
    help = 'Creates an owner user and associates them with a restaurant.'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, help='The username for the owner.')
        parser.add_argument('--password', type=str, help='The password for the owner.')
        parser.add_argument('--email', type=str, help='The email for the owner.')
        parser.add_argument('--restaurant_name', type=str, help='The name of the restaurant to associate with the owner.')

    def handle(self, *args, **options):
        User = get_user_model()
        username = options['username']
        password = options['password']
        email = options['email']
        restaurant_name = options['restaurant_name']

        if not all([username, password, email, restaurant_name]):
            self.stderr.write(self.style.ERROR('Username, password, email, and restaurant name are required.'))
            return

        restaurant, created = Restaurant.objects.get_or_create(name=restaurant_name)
        if created:
            self.stdout.write(self.style.SUCCESS(f'Successfully created restaurant "{restaurant_name}"'))

        if User.objects.filter(username=username).exists():
            self.stderr.write(self.style.ERROR(f'User with username "{username}" already exists.'))
            return

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='Owner',
            restaurant=restaurant
        )
        user.is_staff = True
        user.is_superuser = True
        user.save()

        self.stdout.write(self.style.SUCCESS(f'Successfully created owner user "{username}" for restaurant "{restaurant_name}"'))
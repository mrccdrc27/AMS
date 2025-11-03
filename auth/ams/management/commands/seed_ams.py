from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from roles.models import Role
from systems.models import System
from system_roles.models import UserSystemRole

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed database with predefined roles and users for the ams system.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding roles and users for the ams system...')
        self.create_roles()
        self.create_users()
        self.stdout.write(self.style.SUCCESS('Done seeding roles and users for the ams system.'))

    def create_roles(self):
        """Create roles specific to the ams system."""
        self.roles = {}
        roles_data = [
            {'name': 'Admin', 'description': 'System administrator with full access'},
            {'name': 'Operator', 'description': 'Standard operator with limited access'},
        ]

        try:
            self.ams_system = System.objects.get(slug='ams')
            for role_data in roles_data:
                role, created = Role.objects.get_or_create(
                    system=self.ams_system,
                    name=role_data['name'],
                    defaults={
                        'description': role_data['description']
                    }
                )
                self.roles[role.name] = role
                if created:
                    self.stdout.write(f'Created role: {role.name}')
                else:
                    self.stdout.write(f'Role already exists: {role.name}')
        except System.DoesNotExist:
            self.stdout.write(self.style.ERROR('ams system does not exist. Please create the system first.'))
            self.ams_system = None

    def create_users(self):
        """Create predefined users for the ams system."""
        if not self.ams_system:
            return

        predefined_users = [
            {
                'first_name': 'Alice',
                'last_name': 'Morgan',
                'email': 'alice.morgan@ams.example.com',
                'username': 'alicem',
                'phone_number': '+639170100001',
                'role': 'Admin',
                'is_staff': True,
                'profile_picture': 'https://i.pravatar.cc/150?img=47',
            },
            {
                'first_name': 'Brian',
                'last_name': 'Torres',
                'email': 'brian.torres@ams.example.com',
                'username': 'briant',
                'phone_number': '+639170100002',
                'role': 'Operator',
                'is_staff': False,
                'profile_picture': 'https://i.pravatar.cc/150?img=12',
            },
            {
                'first_name': 'Carla',
                'last_name': 'Diaz',
                'email': 'carla.diaz@ams.example.com',
                'username': 'carlad',
                'phone_number': '+639170100003',
                'role': 'Operator',
                'is_staff': False,
                'profile_picture': 'https://i.pravatar.cc/150?img=22',
            },
            {
                'first_name': 'Edward',
                'last_name': 'Kim',
                'email': 'edward.kim@ams.example.com',
                'username': 'edwardk',
                'phone_number': '+639170100004',
                'role': 'Admin',
                'is_staff': True,
                'profile_picture': 'https://i.pravatar.cc/150?img=33',
            },
        ]

        for user_data in predefined_users:
            role = self.roles.get(user_data['role'])
            if not role:
                self.stdout.write(self.style.ERROR(f"Role '{user_data['role']}' does not exist in self.roles. Skipping user {user_data['email']}"))
                continue

            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'phone_number': user_data['phone_number'],
                    'is_active': True,
                    'is_staff': user_data['is_staff'],
                }
            )
            if created:
                user.set_password('password123')  # Default password
                user.save()
                self.stdout.write(f'Created user: {user.email} ({role.name})')
            else:
                self.stdout.write(f'User already exists: {user.email}')

            # Now create or update the UserSystemRole
            try:
                user_role, ur_created = UserSystemRole.objects.get_or_create(
                    user=user,
                    system=self.ams_system,
                    role=role
                )

                if ur_created:
                    self.stdout.write(f'Assigned role {role.name} to {user.email} in {self.ams_system.name} system')
                else:
                    self.stdout.write(f'User {user.email} already has role {role.name} in {self.ams_system.name} system')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error assigning role to user: {str(e)}'))
                self.stdout.write(self.style.WARNING(f"Available fields in UserSystemRole: {[f.name for f in UserSystemRole._meta.get_fields()]}"))

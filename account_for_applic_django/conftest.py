import pytest

from category.models import Category
from statuses.models import RequestStatus
from user_requests.models import UserRequest


@pytest.fixture
def test_user(db, django_user_model):
    return django_user_model.objects.create_user(
        username='test_user',
        email='test@example.com',
        password='TestPassword123!',
    )


@pytest.fixture
def user_profile(db, test_user):
    from users.models import UserProfile

    profile = UserProfile.objects.get_or_create(
        user=test_user,
        defaults={
            'role': UserProfile.RoleChoises.USER,
        },
    )[0]

    return profile


@pytest.fixture
def login_client(client):
    def _login(user):
        client.force_login(user)
        return client

    return _login


@pytest.fixture
def group_factory(db):
    from django.contrib.auth.models import Group, Permission

    def _make_group(name, permission_codes):
        group = Group.objects.get_or_create(
            name=name
        )[0]

        permissions = []

        for app_label, codename in permission_codes:
            permission = Permission.objects.get(
                content_type__app_label=app_label,
                codename=codename,
            )
            permissions.append(permission)

        group.permissions.set(permissions)

        return group

    return _make_group


@pytest.fixture
def operator_group(group_factory):
    return group_factory(
        'Операторы',
        [
            ('user_requests', 'view_userrequest'),
            ('user_requests', 'view_all_requests'),
            ('user_requests', 'change_request_status'),
        ],
    )


@pytest.fixture
def specialist_group(group_factory):
    return group_factory(
        'Специалисты',
        [
            ('user_requests', 'view_userrequest'),
            ('user_requests', 'view_all_requests'),
            ('answers', 'view_answer'),
            ('answers', 'add_answer'),
            ('answers', 'change_answer'),
        ],
    )


@pytest.fixture
def app_admin_group(group_factory):
    return group_factory(
        'Администраторы приложения',
        [
            ('user_requests', 'add_userrequest'),
            ('user_requests', 'view_userrequest'),
            ('user_requests', 'change_userrequest'),
            ('user_requests', 'delete_userrequest'),
            ('user_requests', 'view_all_requests'),
            ('user_requests', 'change_request_status'),
            ('user_requests', 'change_own_request'),
            ('user_requests', 'delete_own_request'),

            ('answers', 'view_answer'),
            ('answers', 'add_answer'),
            ('answers', 'change_answer'),
            ('answers', 'delete_answer'),

            ('users', 'view_userprofile'),

            ('category', 'view_category'),
            ('category', 'add_category'),
            ('category', 'change_category'),
            ('category', 'delete_category'),
        ],
    )


@pytest.fixture
def operator_user(db, django_user_model, operator_group):
    user = django_user_model.objects.create_user(
        username='test_operator',
        email='operator@example.com',
        password='TestPassword123!',
        is_staff=True,
        is_superuser=False,
    )

    user.groups.add(operator_group)

    return user


@pytest.fixture
def specialist_user(db, django_user_model, specialist_group):
    user = django_user_model.objects.create_user(
        username='test_specialist',
        email='specialist@example.com',
        password='TestPassword123!',
        is_staff=True,
        is_superuser=False,
    )

    user.groups.add(specialist_group)

    return user


@pytest.fixture
def app_admin_user(db, django_user_model, app_admin_group):
    user = django_user_model.objects.create_user(
        username='test_app_admin',
        email='app_admin@example.com',
        password='TestPassword123!',
        is_staff=True,
        is_superuser=False,
    )

    user.groups.add(app_admin_group)

    return user


@pytest.fixture
def media_root(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


@pytest.fixture
def category(db):
    return Category.objects.create(
        name='Тестовая категория'
    )


@pytest.fixture
def new_status(db):
    return RequestStatus.objects.get_or_create(
        name='Новая'
    )[0]


@pytest.fixture
def user_request_factory(
    db,
    test_user,
    category,
    new_status,
):
    """Фабрика для создания тестовых заявок."""

    def create_request(**kwargs):
        data = {
            'user': test_user,
            'category': category,
            'status': new_status,
            'description': 'Тестовое описание заявки',
            'priority': UserRequest.Priority.MEDIUM,
        }

        data.update(kwargs)

        return UserRequest.objects.create(**data)

    return create_request


@pytest.fixture
def request_owner(db, django_user_model, group_factory):
    user = django_user_model.objects.create_user(
        username='request_owner',
        email='owner@example.com',
        password='TestPassword123!',
    )

    group = group_factory(
        'Тестовые пользователи',
        [
            ('user_requests', 'view_userrequest'),
            ('user_requests', 'add_userrequest'),
            ('user_requests', 'change_own_request'),
            ('user_requests', 'delete_own_request'),
        ],
    )

    user.groups.add(group)

    return user


@pytest.fixture
def locmem_email_backend(settings):
    settings.MAILERS = {
        'default': {
            'BACKEND': (
                'django.core.mail.backends.locmem.EmailBackend'
            ),
        },
    }


@pytest.fixture
def answer_factory(db):
    from answers.models import Answer

    def create_answer(
        request_item,
        author=None,
        text='Тестовый ответ',
        **kwargs,
    ):
        return Answer.objects.create(
            request=request_item,
            author=author,
            text=text,
            **kwargs,
        )

    return create_answer


@pytest.fixture
def completed_status(db):
    return RequestStatus.objects.get_or_create(
        name='Завершена'
    )[0]

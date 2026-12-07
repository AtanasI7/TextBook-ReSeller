from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


def test_admin_user_list_opens(admin_client):
    response = admin_client.get(reverse("admin:accounts_user_changelist"))

    assert response.status_code == 200


def test_admin_profile_list_opens(admin_client):
    response = admin_client.get(reverse("admin:accounts_profile_changelist"))

    assert response.status_code == 200


def test_admin_user_edit_page_opens(admin_client, user):
    url = reverse("admin:accounts_user_change", args=[user.pk])

    response = admin_client.get(url)

    assert response.status_code == 200


def test_admin_can_add_user_with_email(admin_client):
    data = {
        "email": "Maria@Example.com",
        "usable_password": "true",
        "password1": "s3cret-pass",
        "password2": "s3cret-pass",
    }

    response = admin_client.post(reverse("admin:accounts_user_add"), data)

    assert response.status_code == 302
    new_user = User.objects.get(email="maria@example.com")
    assert new_user.profile.display_name == ""


def test_admin_rejects_duplicate_email(admin_client, user):
    data = {
        "email": "IVAN@example.com",
        "usable_password": "true",
        "password1": "s3cret-pass",
        "password2": "s3cret-pass",
    }

    response = admin_client.post(reverse("admin:accounts_user_add"), data)

    assert response.status_code == 200
    assert User.objects.count() == 2
